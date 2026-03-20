# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402


@dataclass
class Stopped(Media):
    """Fired when the recorder has been stopped and all the media has been written to storage."""
    pass
