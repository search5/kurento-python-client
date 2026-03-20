# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats
from .RTCDataChannelState import RTCDataChannelState


@dataclass
class RTCDataChannelStats(RTCStats):
    """Statistics related to RTC data channels."""
    label: str
    protocol: str
    datachannelid: int
    state: RTCDataChannelState
    messagesSent: int
    bytesSent: int
    messagesReceived: int
    bytesReceived: int
