# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from enum import Enum


class RTCStatsIceCandidatePairState(Enum):
    """Represents the state of the checklist for the local and remote candidates in a pair."""
    frozen = "frozen"
    waiting = "waiting"
    inprogress = "inprogress"
    failed = "failed"
    succeeded = "succeeded"
    cancelled = "cancelled"
