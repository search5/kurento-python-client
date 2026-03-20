"""kmd.json doc 필드에 .po 번역을 적용합니다."""
from __future__ import annotations

import copy
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PO_DIR = ROOT / "kmd" / "translations"


def _parse_po(path: Path) -> dict[str, str]:
    """msgid→msgstr 매핑을 읽습니다."""
    if not path.exists():
        return {}

    result: dict[str, str] = {}
    with open(path, encoding="utf-8") as f:
        content = f.read()

    entries = re.findall(
        r'msgid\s+((?:"[^"]*"\s*)+)\s*msgstr\s+((?:"[^"]*"\s*)+)',
        content,
    )
    for msgid_raw, msgstr_raw in entries:
        msgid = _unescape(msgid_raw)
        msgstr = _unescape(msgstr_raw)
        if msgid and msgstr:
            result[msgid] = msgstr
    return result


def _unescape(raw: str) -> str:
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', raw)
    text = "".join(parts)
    text = text.replace("\\n", "\n").replace('\\"', '"').replace("\\\\", "\\")
    return text.strip()


def apply_translations(kmd: dict[str, Any], lang: str) -> dict[str, Any]:
    """kmd dict의 doc 필드를 .po 번역으로 대체합니다.

    번역이 없는 항목은 원본(영문)을 유지합니다.
    """
    module_name = kmd.get("name", "")
    po_path = PO_DIR / lang / f"{module_name}.po"
    translations = _parse_po(po_path)

    if not translations:
        return kmd

    result = copy.deepcopy(kmd)
    _apply_docs(result, translations)
    return result


def _apply_docs(obj: Any, translations: dict[str, str]) -> None:
    if isinstance(obj, dict):
        if "doc" in obj and isinstance(obj["doc"], str):
            original = obj["doc"].strip()
            if original in translations:
                obj["doc"] = translations[original]
        for value in obj.values():
            _apply_docs(value, translations)
    elif isinstance(obj, list):
        for item in obj:
            _apply_docs(item, translations)
