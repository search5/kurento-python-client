# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .IceComponentState import IceComponentState


@dataclass
class IceConnection:
    """The ICE connection state for a certain stream and component."""
    streamId: str
    componentId: int
    state: IceComponentState
