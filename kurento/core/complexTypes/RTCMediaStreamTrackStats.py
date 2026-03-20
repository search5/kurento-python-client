# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .RTCStats import RTCStats


@dataclass
class RTCMediaStreamTrackStats(RTCStats):
    """Statistics related to the media stream."""
    trackIdentifier: str
    remoteSource: bool
    ssrcIds: list[str]
    frameWidth: int
    frameHeight: int
    framesPerSecond: float
    framesSent: int
    framesReceived: int
    framesDecoded: int
    framesDropped: int
    framesCorrupted: int
    audioLevel: float
    echoReturnLoss: float
    echoReturnLossEnhancement: float
