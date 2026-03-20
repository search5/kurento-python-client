# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402
from ..complexTypes.DtlsConnectionState import DtlsConnectionState


@dataclass
class DtlsConnectionStateChange(Media):
    """Event fired when and ICE component DTLS connection state changes.
See :class:`DtlsComponentState` for a list of possible states.
    """
    streamId: str
    componentId: str
    connectionId: str
    state: DtlsConnectionState
