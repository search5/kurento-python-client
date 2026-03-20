# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from enum import Enum


class StatsType(Enum):
    """The type of the object."""
    inboundrtp = "inboundrtp"
    outboundrtp = "outboundrtp"
    session = "session"
    datachannel = "datachannel"
    track = "track"
    transport = "transport"
    candidatepair = "candidatepair"
    localcandidate = "localcandidate"
    remotecandidate = "remotecandidate"
    element = "element"
    endpoint = "endpoint"
