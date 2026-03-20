# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class IceCandidate:
    """IceCandidate representation based on ``RTCIceCandidate`` interface.
@see `ice candidate interface <https://www.w3.org/TR/2018/CR-webrtc-20180927/#rtcicecandidate-interface>`_
    """
    candidate: str
    sdpMid: str
    sdpMLineIndex: int
