# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .ElementStats import ElementStats
from .MediaLatencyStat import MediaLatencyStat


@dataclass
class EndpointStats(ElementStats):
    """A dictionary that represents the stats gathered in the endpoint element."""
    E2ELatency: list[MediaLatencyStat]
