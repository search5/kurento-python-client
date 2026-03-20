# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media


@dataclass
class MediaSessionTerminated(Media):
    """Event raised when the endpoint has finished its operation and the connection has
been tore down.

This event contains no data, and will be raised in these scenarios:

- An *HttpEndpoint* has finished serving on its URL, or the URL expired.
    """
    pass
