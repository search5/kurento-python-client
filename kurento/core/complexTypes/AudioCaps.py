# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .AudioCodec import AudioCodec


@dataclass
class AudioCaps:
    """Format for audio media"""
    codec: AudioCodec
    bitrate: int
