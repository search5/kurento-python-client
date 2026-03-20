# AUTO-GENERATED from filters.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402


@dataclass
class CodeFound(Media):
    """Event raised by a :class:`ZBarFilter` when a code is found in the data being streamed."""
    codeType: str
    value: str
