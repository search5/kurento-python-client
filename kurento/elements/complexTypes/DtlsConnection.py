# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .DtlsConnectionState import DtlsConnectionState


@dataclass
class DtlsConnection:
    """The DTLS connection state for a certain stream and component."""
    streamId: str
    componentId: str
    connectionId: str
    state: DtlsConnectionState
