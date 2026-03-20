# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from .ModuleInfo import ModuleInfo
from .ServerType import ServerType


@dataclass
class ServerInfo:
    """Description of the media server"""
    version: str
    modules: list[ModuleInfo]
    type: ServerType
    capabilities: list[str]
