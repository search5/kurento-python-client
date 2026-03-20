# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats
from .RTCStatsIceCandidateType import RTCStatsIceCandidateType


@dataclass
class RTCIceCandidateAttributes(RTCStats):
    ipAddress: str
    portNumber: int
    transport: str
    candidateType: RTCStatsIceCandidateType
    priority: int
    addressSourceUrl: str
