# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402
from ..complexTypes.IceCandidatePair import IceCandidatePair


@dataclass
class NewCandidatePairSelected(Media):
    """Event fired when a new pair of ICE candidates is used by the ICE library.
This could also happen in the middle of a session, though not likely.
    """
    candidatePair: IceCandidatePair
