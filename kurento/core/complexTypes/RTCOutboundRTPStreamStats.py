# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCRTPStreamStats import RTCRTPStreamStats


@dataclass
class RTCOutboundRTPStreamStats(RTCRTPStreamStats):
    """Statistics that represents the measurement metrics for the outgoing media stream."""
    packetsSent: int
    bytesSent: int
    targetBitrate: float
    roundTripTime: float
