# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402


@dataclass
class Recording(Media):
    """Fired when the recoding effectively starts. ie: Media is received by the recorder, and ``record()`` method has been called."""
    pass
