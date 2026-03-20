# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ModuleInfo:
    """Description of a loaded modules"""
    version: str
    name: str
    generationTime: str
    factories: list[str]
