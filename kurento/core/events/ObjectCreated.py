# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .RaiseBase import RaiseBase


@dataclass
class ObjectCreated(RaiseBase):
    """Indicates that an object has been created on the media server"""
    object: str
