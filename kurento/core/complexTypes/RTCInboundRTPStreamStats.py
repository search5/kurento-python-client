# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCRTPStreamStats import RTCRTPStreamStats


@dataclass
class RTCInboundRTPStreamStats(RTCRTPStreamStats):
    """Statistics that represents the measurement metrics for the incoming media stream."""
    packetsReceived: int
    bytesReceived: int
    jitter: float
