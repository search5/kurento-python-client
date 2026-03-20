# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats
from .RTCStatsIceCandidatePairState import RTCStatsIceCandidatePairState


@dataclass
class RTCIceCandidatePairStats(RTCStats):
    transportId: str
    localCandidateId: str
    remoteCandidateId: str
    state: RTCStatsIceCandidatePairState
    priority: int
    nominated: bool
    writable: bool
    readable: bool
    bytesSent: int
    bytesReceived: int
    roundTripTime: float
    availableOutgoingBitrate: float
    availableIncomingBitrate: float
