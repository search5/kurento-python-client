# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass
from ..complexTypes.Tag import Tag


@dataclass
class RaiseBase:
    source: str
    timestampMillis: str
    tags: list[Tag]
