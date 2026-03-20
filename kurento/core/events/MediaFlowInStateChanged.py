# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.MediaFlowState import MediaFlowState
from ..complexTypes.MediaType import MediaType


@dataclass
class MediaFlowInStateChanged(Media):
    """Fired when the incoming media flow begins or ends. The event contains:

- State: whether the endpoint is receiving media (FLOWING) or not (NOT_FLOWING).
- padName. The name of the pad that changed state.
- MediaType: The type of media flowing.
    """
    state: MediaFlowState
    padName: str
    mediaType: MediaType
