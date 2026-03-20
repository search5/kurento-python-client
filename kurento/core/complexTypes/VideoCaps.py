# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .VideoCodec import VideoCodec
from .Fraction import Fraction


@dataclass
class VideoCaps:
    """Format for video media"""
    codec: VideoCodec
    framerate: Fraction
