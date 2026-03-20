# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .RaiseBase import RaiseBase


@dataclass
class Media(RaiseBase):
    """Base for all events raised by elements in the Kurento media server."""
    type: str
