# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .Stats import Stats
from .MediaLatencyStat import MediaLatencyStat


@dataclass
class ElementStats(Stats):
    """A dictionary that represents the stats gathered in the media element."""
    inputLatency: list[MediaLatencyStat]
