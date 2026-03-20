# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .StatsType import StatsType


@dataclass
class Stats:
    """A dictionary that represents the stats gathered."""
    id: str
    type: StatsType
    timestampMillis: int
