# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class OfferOptions:
    """Used to customize the offer created by ``SdpEndpoint.generateOffer``."""
    offerToReceiveAudio: Optional[bool] = True
    offerToReceiveVideo: Optional[bool] = True
