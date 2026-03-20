# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats


@dataclass
class RTCRTPStreamStats(RTCStats):
    """Statistics for the RTP stream"""
    ssrc: str
    associateStatsId: str
    isRemote: bool
    mediaTrackId: str
    transportId: str
    codecId: str
    firCount: int
    pliCount: int
    nackCount: int
    sliCount: int
    remb: int
    packetsLost: int
    fractionLost: float
