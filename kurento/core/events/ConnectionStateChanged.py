# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.ConnectionState import ConnectionState


@dataclass
class ConnectionStateChanged(Media):
    """This event is raised when the connection between two peers changes. It contains the old and the new state. Possible values are

- CONNECTED
- DISCONNECTED
    """
    oldState: ConnectionState
    newState: ConnectionState
