# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .MediaElement import MediaElement


class Endpoint(MediaElement):
    """Base interface for all end points.

  An Endpoint is a :class:`MediaElement` that allows Kurento to exchange
  media contents with external systems, supporting different transport protocols
  and mechanisms, such as RTP, WebRTC, HTTP(s), ``file://`` URLs, etc.

  An ``Endpoint`` may contain both sources and sinks for different media types,
  to provide bidirectional communication.
    """
    pass
