# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class IceCandidatePair:
    """The ICE candidate pair used by the ICE library, for a certain stream."""
    streamId: str
    componentId: int
    localCandidate: str
    remoteCandidate: str
