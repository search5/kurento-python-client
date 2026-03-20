# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402


@dataclass
class EndOfStream(Media):
    """Event raised when the stream that the element sends out is finished."""
    pass
