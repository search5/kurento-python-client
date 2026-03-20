# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RembParams:
    """Defines values for parameters of congestion control"""
    packetsRecvIntervalTop: Optional[int] = 100
    exponentialFactor: Optional[float] = 0.04
    linealFactorMin: Optional[int] = None
    linealFactorGrade: Optional[float] = 30
    decrementFactor: Optional[float] = 0.5
    thresholdFactor: Optional[float] = 0.8
    upLosses: Optional[int] = 12
    rembOnConnect: Optional[int] = 300000
