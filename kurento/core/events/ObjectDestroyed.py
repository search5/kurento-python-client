# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .RaiseBase import RaiseBase


@dataclass
class ObjectDestroyed(RaiseBase):
    """Indicates that an object has been destroyed on the media server"""
    objectId: str
