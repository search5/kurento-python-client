# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from dataclasses import dataclass

from kurento.core.events import Media  # noqa: E402
from kurento.core import MediaType  # noqa: E402


@dataclass
class OnKeySoftLimit(Media):
    """Fired when encryption is used and any stream reached the soft key usage limit, which means it will expire soon."""
    mediaType: MediaType
