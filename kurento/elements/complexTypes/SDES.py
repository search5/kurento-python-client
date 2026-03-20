# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .CryptoSuite import CryptoSuite


@dataclass
class SDES:
    """Security Descriptions for Media Streams"""
    key: Optional[str] = None
    keyBase64: Optional[str] = None
    crypto: Optional[CryptoSuite] = None
