#!/usr/bin/env python3
"""kmd.json → Python 코드 생성.

Usage:
    python tools/generate.py [--lang=LANG] [module]

Examples:
    python tools/generate.py              # 전체 모듈
    python tools/generate.py core         # core만
    python tools/generate.py --lang=ko    # 한국어 번역
"""
from __future__ import annotations

import json
import re
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

from preprocess import preprocess_kmd

ROOT = Path(__file__).resolve().parent.parent

MODULES: dict[str, str] = {
    "core": "kmd/core.kmd.json",
    "elements": "kmd/elements.kmd.json",
    "filters": "kmd/filters.kmd.json",
}

OUTPUT_BASE: dict[str, Path] = {
    "core": ROOT / "kurento" / "core",
    "elements": ROOT / "kurento" / "elements",
    "filters": ROOT / "kurento" / "filters",
}

XSL = ROOT / "templates" / "python" / "main.xsl"

MODULE_IMPORTS: dict[str, list[dict[str, str]]] = {
    "core": [],
    "elements": [{"name": "core", "version": "^7.1.0"}],
    "filters": [{"name": "core", "version": "^7.1.0"}, {"name": "elements", "version": "^7.1.0"}],
}


def load_kmd(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r'(?<!:)//[^\n]*', '', text)
    return json.loads(text, strict=False)


def merge_kmd_files(main_path: Path) -> dict[str, Any]:
    main = load_kmd(main_path)
    module_name = main["name"]
    kmd_dir = main_path.parent

    for key in ("remoteClasses", "complexTypes", "events"):
        if key not in main:
            main[key] = []

    if not main.get("imports") and module_name in MODULE_IMPORTS:
        main["imports"] = MODULE_IMPORTS[module_name]

    for sub_path in sorted(kmd_dir.glob(f"{module_name}.*.kmd.json")):
        try:
            sub = load_kmd(sub_path)
        except Exception as e:
            print(f"  Warning: Failed to load {sub_path.name}: {e}")
            continue
        for key in ("remoteClasses", "complexTypes", "events"):
            main[key].extend(sub.get(key, []))
        sub_name = sub_path.stem.split(".", 1)[1] if "." in sub_path.stem else sub_path.stem
        print(f"  Merged: {sub_path.name} (+{sub_name})")

    return main


def xslt_transform(kmd: dict[str, Any], xsl_path: Path) -> str:
    from saxonche import PySaxonProcessor

    kmd_str = json.dumps(kmd, ensure_ascii=False)
    escaped = saxutils.escape(kmd_str, {'"': "&quot;"})

    src_xml = Path("/tmp/kmd_src.xml")
    src_xml.write_text(f'<root kmd="{escaped}"/>', encoding="utf-8")

    with PySaxonProcessor(license=False) as proc:
        xslt = proc.new_xslt30_processor()
        exe = xslt.compile_stylesheet(stylesheet_file=str(xsl_path))
        result = exe.transform_to_string(source_file=str(src_xml))
        if exe.exception_occurred:
            raise RuntimeError(f"XSLT error: {xslt.error_message}")

    return result


def split_and_write(result: str, output_dir: Path) -> int:
    file_pattern = re.compile(r'###FILE:(.+?)###\n')
    parts = file_pattern.split(result)
    count = 0
    for i in range(1, len(parts), 2):
        filename = parts[i].strip()
        content = parts[i + 1].replace("###FILE_BOUNDARY###", "").strip() + "\n"
        if not filename:
            continue
        filepath = output_dir / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(content, encoding="utf-8")
        count += 1
    return count


def generate(kmd_path: Path, output_dir: Path, lang: str | None = None) -> None:
    kmd = merge_kmd_files(kmd_path)
    if lang and lang != "en":
        from translate import apply_translations
        kmd = apply_translations(kmd, lang)
    processed = preprocess_kmd(kmd)
    result = xslt_transform(processed, XSL)
    count = split_and_write(result, output_dir)
    print(f"  Generated: {count} files in {output_dir}")


def main() -> None:
    args = sys.argv[1:]

    lang: str | None = None
    for arg in args[:]:
        if arg.startswith("--lang="):
            lang = arg.split("=", 1)[1]
            args.remove(arg)

    target = args[0] if args else None
    modules = {target: MODULES[target]} if target else MODULES

    lang_label = f" ({lang})" if lang and lang != "en" else ""
    for name, kmd_rel in modules.items():
        kmd_path = ROOT / kmd_rel
        if not kmd_path.exists():
            print(f"  Skipping {name}: {kmd_path} not found")
            continue
        print(f"Processing {name}{lang_label}...")
        out = OUTPUT_BASE[name]
        if lang and lang != "en":
            parts = list(out.parts)
            for i, part in enumerate(parts):
                if part == "kurento":
                    parts[i] = f"kurento-{lang}"
                    break
            out = Path(*parts)
        generate(kmd_path, out, lang)

    print("Done.")


if __name__ == "__main__":
    main()
