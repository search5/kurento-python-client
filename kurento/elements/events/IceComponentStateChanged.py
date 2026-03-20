# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402
from ..complexTypes.IceComponentState import IceComponentState


@dataclass
class IceComponentStateChanged(Media):
    """Event fired when and ICE component state changes.
See :class:`IceComponentState` for a list of possible states.
    """
    streamId: int
    componentId: int
    state: IceComponentState
