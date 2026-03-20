# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .MediaElement import MediaElement


class Filter(MediaElement):
    """Base interface for all filters.

  This is a certain type of :class:`MediaElement`, that processes media
  injected through its sinks, and delivers the outcome through its sources.
    """
    pass
