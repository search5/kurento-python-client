"""kmd.json doc 필드 HTML/RST → Sphinx RST 변환 전처리기."""
from __future__ import annotations

import copy
import html
import re
from html.parser import HTMLParser
from typing import Any


class _ListConverter(HTMLParser):
    """HTML <ul>/<li> 중첩 구조를 RST 리스트로 변환하는 파서.

    RST 중첩 리스트는 하위 리스트 앞에 빈 줄이 필요하다::

        - outer item

          - inner item 1
          - inner item 2

        - next outer item
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._depth: int = -1
        self._in_li: bool = False
        self._li_buffer: list[str] = []
        self._result: list[str] = []
        self._non_list_buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in ("ul", "ol"):
            # <li> 안에서 하위 <ul>이 시작되면 현재 <li> 텍스트를 먼저 flush
            if self._in_li and self._li_buffer:
                self._flush_li()
                self._in_li = False
            self._flush_non_list()
            self._depth += 1
            # 하위 리스트 앞에 빈 줄 삽입 (RST 요구사항)
            if self._depth > 0 and self._result:
                self._result.append("")
        elif tag == "li":
            self._flush_li()
            self._in_li = True
            self._li_buffer = []
        elif self._in_li:
            pass
        else:
            attr_str = "".join(f' {k}="{v}"' if v else f" {k}" for k, v in attrs)
            self._non_list_buffer.append(f"<{tag}{attr_str}>")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in ("ul", "ol"):
            self._flush_li()
            self._depth -= 1
            # 하위 리스트 끝나고 빈 줄 삽입
            if self._depth >= 0 and self._result:
                self._result.append("")
        elif tag == "li":
            self._flush_li()
            self._in_li = False
        elif not self._in_li:
            self._non_list_buffer.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self._in_li:
            self._li_buffer.append(data)
        else:
            self._non_list_buffer.append(data)

    def handle_entityref(self, name: str) -> None:
        self.handle_data(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.handle_data(f"&#{name};")

    def _flush_li(self) -> None:
        if not self._li_buffer:
            return
        content = "".join(self._li_buffer)
        content = re.sub(r"\s+", " ", content).strip()
        if not content:
            self._li_buffer = []
            return
        indent = "  " * max(self._depth, 0)
        self._result.append(f"{indent}- {content}")
        self._li_buffer = []

    def _flush_non_list(self) -> None:
        if self._non_list_buffer:
            combined = "".join(self._non_list_buffer)
            if combined.strip():
                self._result.append(combined)
            self._non_list_buffer = []

    def get_result(self) -> str:
        self._flush_li()
        self._flush_non_list()
        return "\n".join(self._result)


def _convert_lists(text: str) -> str:
    """HTML의 <ul>/<li> 중첩 구조를 RST 리스트로 변환.

    리스트 밖의 텍스트와 태그는 그대로 유지합니다.
    """
    # <ul>이 없으면 변환 불필요
    if "<ul" not in text.lower() and "<ol" not in text.lower():
        return text

    parser = _ListConverter()
    parser.feed(text)
    return parser.get_result()


def _strip_inline_newlines(text: str) -> str:
    """인라인 마크업 안의 줄바꿈을 공백으로 치환.

    RST의 ``code``, **bold**, *italic* 마크업은 한 줄 안에서만 유효하므로,
    여러 줄에 걸친 경우 줄바꿈을 공백으로 바꿔야 한다.
    """
    # `` ... `` (code)
    def _flatten(m: re.Match[str]) -> str:
        inner = m.group(1).replace("\n", " ").strip()
        return f"``{inner}``"
    text = re.sub(r"``((?:(?!``).)+?)``", _flatten, text, flags=re.DOTALL)

    # ** ... ** (bold)
    def _flatten_bold(m: re.Match[str]) -> str:
        inner = m.group(1).replace("\n", " ").strip()
        if not inner:
            return ""
        return f"**{inner}**"
    text = re.sub(r"\*\*((?:(?!\*\*).)+?)\*\*", _flatten_bold, text, flags=re.DOTALL)

    # * ... * (italic) — 단, ** 와 겹치지 않도록 주의
    def _flatten_italic(m: re.Match[str]) -> str:
        inner = m.group(1).replace("\n", " ").strip()
        if not inner:
            return ""
        return f"*{inner}*"
    text = re.sub(r"(?<!\*)\*(?!\*)((?:(?<!\*)\*(?!\*)|[^*])+?)(?<!\*)\*(?!\*)", _flatten_italic, text, flags=re.DOTALL)

    return text


def doc_to_docstring(doc: str) -> str:
    """kmd doc 필드 → Sphinx RST docstring 변환.

    처리 순서:
    1. HTML 태그 → RST (먼저 처리 — <code> 안의 :rom: 충돌 방지)
    2. RST 크로스레퍼런스 변환
    3. HTML 엔티티 처리
    4. 인라인 마크업 정리 (멀티라인 → 단일라인)
    5. 공백 정리
    """
    if not doc or not doc.strip():
        return ""

    text = doc

    # --- 1. HTML 태그 → RST ---

    # <a href> URL을 플레이스홀더로 보호
    links: list[str] = []

    def _replace_anchor(m: re.Match[str]) -> str:
        url = m.group(1) or m.group(2)
        label = m.group(3).strip()
        # 멀티라인 라벨 → 단일라인
        label = re.sub(r"\s+", " ", label)
        if not label:
            label = url
        placeholder = f"\x00LINK{len(links)}\x00"
        links.append(f"`{label} <{url}>`_")
        return placeholder

    text = re.sub(
        r"""<a\s+[^>]*?href\s*=\s*(?:'([^']*)'|"([^"]*)")[^>]*>(.*?)</a>""",
        _replace_anchor,
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    # Inline tags — 내부 줄바꿈을 먼저 공백으로 치환한 후 변환
    def _code_repl(m: re.Match[str]) -> str:
        inner = re.sub(r"\s+", " ", m.group(1).strip())
        return f"``{inner}``"

    def _bold_repl(m: re.Match[str]) -> str:
        inner = re.sub(r"\s+", " ", m.group(1).strip())
        return f"**{inner}**" if inner else ""

    def _italic_repl(m: re.Match[str]) -> str:
        inner = re.sub(r"\s+", " ", m.group(1).strip())
        return f"*{inner}*" if inner else ""

    text = re.sub(r"<code>(.*?)</code>", _code_repl, text, flags=re.DOTALL)
    text = re.sub(r"<b>(.*?)</b>", _bold_repl, text, flags=re.DOTALL)
    text = re.sub(r"<strong>(.*?)</strong>", _bold_repl, text, flags=re.DOTALL)
    text = re.sub(r"<i>(.*?)</i>", _italic_repl, text, flags=re.DOTALL)
    text = re.sub(r"<em>(.*?)</em>", _italic_repl, text, flags=re.DOTALL)

    # Headings
    def _heading(m: re.Match[str]) -> str:
        title = re.sub(r"\s+", " ", m.group(1).strip())
        return f"\n\n{title}\n{'~' * len(title)}\n"

    text = re.sub(r"<h2>(.*?)</h2>", _heading, text, flags=re.DOTALL | re.IGNORECASE)

    # Lists — HTML 파서로 중첩 구조를 정확히 변환
    text = _convert_lists(text)

    # Definition list <dl>/<dt>/<dd>
    text = re.sub(r"<dt>(.*?)</dt>", lambda m: f"\n{re.sub(r'<[^>]+>', '', m.group(1)).strip()}", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<dd>(.*?)</dd>", lambda m: f"  {re.sub(r'<[^>]+>', '', m.group(1)).strip()}", text, flags=re.DOTALL | re.IGNORECASE)

    # Block tags → newlines
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?p>", "\n\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?ol>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?dl>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?blockquote>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<hr\s*/?>", "\n\n", text, flags=re.IGNORECASE)

    # Remove remaining HTML tags (but not RST link URLs like <https://...>)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)

    # Restore link placeholders
    for i, link_rst in enumerate(links):
        text = text.replace(f"\x00LINK{i}\x00", link_rst)

    # --- 2. RST 크로스레퍼런스 변환 ---
    # :rom:cls:`X <Y>` → :class:`~X` (tilde로 짧은 이름만 표시)
    text = re.sub(r":rom:cls:`([^<`]+)\s*<[^>]+>`", lambda m: f":class:`{m.group(1).strip()}`", text)
    # :rom:cls:`X` → :class:`X`
    text = re.sub(r":rom:cls:`([^`]+)`", r":class:`\1`", text)
    # :rom:attr:`X` → :attr:`X`
    text = re.sub(r":rom:attr:`([^`]+)`", r":attr:`\1`", text)
    # :rom:meth:`X` → :meth:`X`
    text = re.sub(r":rom:meth:`([^`]+)`", r":meth:`\1`", text)
    # :rom:evt:`X` → :class:`X` (:rom:evnt: 오타도 처리)
    text = re.sub(r":rom:evn?t:`([^`]+)`", r":class:`\1`", text)
    # :rom:enum:`X` → :class:`X`
    text = re.sub(r":rom:enum:`([^`]+)`", r":class:`\1`", text)

    # --- 3. HTML 엔티티 처리 ---
    text = html.unescape(text)

    # --- 4. 인라인 마크업 정리 ---
    text = _strip_inline_newlines(text)

    # --- 5. 공백 정리 ---
    # 연속 빈 줄을 하나로
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 각 줄의 trailing whitespace 제거
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    # 앞뒤 trim
    text = text.strip()

    return text


def preprocess_kmd(kmd: dict[str, Any]) -> dict[str, Any]:
    """kmd 딕셔너리의 모든 doc 필드를 재귀적으로 변환 (원본 변경 없음)."""
    result = copy.deepcopy(kmd)
    _convert_docs(result)
    return result


def _convert_docs(obj: Any) -> None:
    """재귀적으로 모든 doc 필드를 변환."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == "doc" and isinstance(value, str):
                obj[key] = doc_to_docstring(value)
            else:
                _convert_docs(value)
    elif isinstance(obj, list):
        for item in obj:
            _convert_docs(item)
