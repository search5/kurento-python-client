# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Fraction:
    """Type that represents a fraction of an integer numerator over an integer denominator"""
    numerator: int
    denominator: int
