# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats


@dataclass
class RTCTransportStats(RTCStats):
    """Statistics related to RTC data channels."""
    bytesSent: int
    bytesReceived: int
    rtcpTransportStatsId: str
    activeConnection: bool
    selectedCandidatePairId: str
    localCertificateId: str
    remoteCertificateId: str
