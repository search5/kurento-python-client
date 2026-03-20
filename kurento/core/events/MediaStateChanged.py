# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.MediaState import MediaState


@dataclass
class MediaStateChanged(Media):
    """This event is fired when the media connection between two peers changes, based on the RTCP packet flow. It contains the old and the new state. Possible values are

- CONNECTED
- DISCONNECTED
    """
    oldState: MediaState
    newState: MediaState
