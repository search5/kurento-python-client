# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.MediaTranscodingState import MediaTranscodingState
from ..complexTypes.MediaType import MediaType


@dataclass
class MediaTranscodingStateChanged(Media):
    """Event fired when an incoming media begins and codec transcoding is either required or not."""
    state: MediaTranscodingState
    binName: str
    mediaType: MediaType
