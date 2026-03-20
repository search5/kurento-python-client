# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .Media import Media
from ..complexTypes.UriEndpointState import UriEndpointState


@dataclass
class UriEndpointStateChanged(Media):
    """Indicates the new state of the endpoint"""
    state: UriEndpointState
