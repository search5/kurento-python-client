# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.MediaType import MediaType


@dataclass
class ElementDisconnected(Media):
    """Indicates that an element has been disconnected from another"""
    sink: str
    mediaType: MediaType
    sourceMediaDescription: str
    sinkMediaDescription: str
