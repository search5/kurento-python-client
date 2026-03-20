#!/usr/bin/env python3
"""Sphinx 빌드 결과 HTML 후처리.

RST에서 지원하지 않는 중첩 인라인 마크업을 HTML 레벨에서 보정합니다.

- <strong> 안의 *text* → <em>text</em>
- <strong> 안의 ``text`` → <code>text</code>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def postprocess_html(html: str) -> str:
    """<strong> 블록 안의 RST 인라인 마크업 잔재를 HTML 태그로 변환."""

    def _fix_strong(m: re.Match[str]) -> str:
        inner = m.group(1)
        # *text* → <em>text</em> (단, ** 제외)
        inner = re.sub(r"(?<!\*)\*(?!\*)([^*]+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", inner)
        # ``text`` → <code>text</code>
        inner = re.sub(r"``([^`]+?)``", r'<code class="docutils literal notranslate"><span class="pre">\1</span></code>', inner)
        return f"<strong>{inner}</strong>"

    return re.sub(r"<strong>(.*?)</strong>", _fix_strong, html, flags=re.DOTALL)


def process_directory(build_dir: Path) -> int:
    """빌드 디렉토리 내 모든 .html 파일을 후처리."""
    count = 0
    for html_file in build_dir.rglob("*.html"):
        original = html_file.read_text(encoding="utf-8")
        processed = postprocess_html(original)
        if processed != original:
            html_file.write_text(processed, encoding="utf-8")
            count += 1
    return count


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python postprocess.py <build_dir> [build_dir ...]")
        sys.exit(1)

    for path_str in sys.argv[1:]:
        build_dir = Path(path_str)
        if not build_dir.is_dir():
            print(f"  Skipping {build_dir}: not a directory")
            continue
        count = process_directory(build_dir)
        print(f"  Post-processed: {count} files in {build_dir}")


if __name__ == "__main__":
    main()
