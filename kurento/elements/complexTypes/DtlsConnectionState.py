# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from enum import Enum


class DtlsConnectionState(Enum):
    """States of a DTLS connection."""
    NEW = "NEW"
    CLOSED = "CLOSED"
    FAILED = "FAILED"
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
