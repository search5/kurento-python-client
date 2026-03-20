# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402
from ..complexTypes.IceCandidate import IceCandidate


@dataclass
class IceCandidateFound(Media):
    """Notifies a new local candidate.
These candidates should be sent to the remote peer, to complete the ICE negotiation process.
    """
    candidate: IceCandidate
