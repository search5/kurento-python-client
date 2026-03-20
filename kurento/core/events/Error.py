# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from .RaiseBase import RaiseBase


@dataclass
class Error(RaiseBase):
    """Fired whenever an undefined error related to the MediaObject has occurred"""
    description: str
    errorCode: int
    type: str
