#!/usr/bin/env python3
"""kmd.json에서 doc 필드를 추출하여 .po 파일을 생성합니다.

Usage:
    python tools/extract_po.py core        # kmd/translations/ko/core.po 생성
    python tools/extract_po.py             # 전체 모듈
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
KMD_DIR = ROOT / "kmd"
PO_DIR = ROOT / "kmd" / "translations" / "ko"

MODULES = {
    "core": "core.kmd.json",
    "elements": "elements.kmd.json",
    "filters": "filters.kmd.json",
}


def load_kmd(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r'(?<!:)//[^\n]*', '', text)
    return json.loads(text, strict=False)


def merge_kmd(main_path: Path) -> dict[str, Any]:
    main = load_kmd(main_path)
    module_name = main["name"]
    for key in ("remoteClasses", "complexTypes", "events"):
        if key not in main:
            main[key] = []
    for sub_path in sorted(main_path.parent.glob(f"{module_name}.*.kmd.json")):
        try:
            sub = load_kmd(sub_path)
        except Exception:
            continue
        for key in ("remoteClasses", "complexTypes", "events"):
            main[key].extend(sub.get(key, []))
    return main


def extract_docs(obj: Any, context: str = "") -> list[tuple[str, str]]:
    """(context, doc) 튜플 리스트를 반환."""
    results: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        name = obj.get("name", "")
        new_context = f"{context}.{name}" if context and name else (name or context)
        if "doc" in obj and isinstance(obj["doc"], str) and obj["doc"].strip():
            results.append((new_context, obj["doc"].strip()))
        for key, value in obj.items():
            if key != "doc":
                results.extend(extract_docs(value, new_context))
    elif isinstance(obj, list):
        for item in obj:
            results.extend(extract_docs(item, context))
    return results


def escape_po(text: str) -> str:
    """PO 파일용 문자열 이스케이프."""
    text = text.replace("\\", "\\\\")
    text = text.replace('"', '\\"')
    lines = text.split("\n")
    if len(lines) == 1:
        return f'"{text}"'
    result = '""' + "\n"
    for i, line in enumerate(lines):
        if i < len(lines) - 1:
            result += f'"{line}\\n"\n'
        else:
            result += f'"{line}"\n'
    return result


def generate_po(module_name: str) -> None:
    kmd_path = KMD_DIR / MODULES[module_name]
    if not kmd_path.exists():
        print(f"  Skipping {module_name}: {kmd_path} not found")
        return

    kmd = merge_kmd(kmd_path)
    docs = extract_docs(kmd)

    po_path = PO_DIR / f"{module_name}.po"

    # 기존 .po가 있으면 번역된 항목 보존
    existing: dict[str, str] = {}
    if po_path.exists():
        existing = _parse_existing_po(po_path)

    with open(po_path, "w", encoding="utf-8") as f:
        f.write(f'# Korean translations for kurento {module_name} module.\n')
        f.write(f'# Extracted from {MODULES[module_name]}\n')
        f.write('#\n')
        f.write('msgid ""\n')
        f.write('msgstr ""\n')
        f.write('"Language: ko\\n"\n')
        f.write('"MIME-Version: 1.0\\n"\n')
        f.write('"Content-Type: text/plain; charset=utf-8\\n"\n')
        f.write('"Content-Transfer-Encoding: 8bit\\n"\n')
        f.write("\n")

        for context, doc in docs:
            msgid_key = doc[:200]  # 키로 사용할 앞부분
            existing_trans = existing.get(msgid_key, "")

            f.write(f"#. {context}\n")
            f.write(f"msgid {escape_po(doc)}\n")
            f.write(f"msgstr {escape_po(existing_trans)}\n")
            f.write("\n")

    count = len(docs)
    translated = sum(1 for _, d in docs if existing.get(d[:200], ""))
    print(f"  {po_path}: {count} entries ({translated} translated)")


def _parse_existing_po(path: Path) -> dict[str, str]:
    """기존 .po 파일에서 msgid→msgstr 매핑을 읽습니다."""
    result: dict[str, str] = {}
    with open(path, encoding="utf-8") as f:
        content = f.read()

    # 간단한 파싱: msgid "..."  msgstr "..." 쌍 추출
    entries = re.findall(
        r'msgid\s+((?:"[^"]*"\s*)+)\s*msgstr\s+((?:"[^"]*"\s*)+)',
        content,
    )
    for msgid_raw, msgstr_raw in entries:
        msgid = _unescape_po(msgid_raw)
        msgstr = _unescape_po(msgstr_raw)
        if msgid and msgstr:
            result[msgid[:200]] = msgstr
    return result


def _unescape_po(raw: str) -> str:
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', raw)
    text = "".join(parts)
    text = text.replace("\\n", "\n").replace('\\"', '"').replace("\\\\", "\\")
    return text.strip()


def main() -> None:
    PO_DIR.mkdir(parents=True, exist_ok=True)

    target = sys.argv[1] if len(sys.argv) > 1 else None
    modules = {target: MODULES[target]} if target else MODULES

    for name in modules:
        print(f"Extracting {name}...")
        generate_po(name)

    print("Done.")


if __name__ == "__main__":
    main()
