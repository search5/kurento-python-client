# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient


class _MediaObjectBase:
    """Base class providing RPC client binding."""

    def __init__(self, client: "KurentoClient", object_id: str) -> None:
        self._client = client
        self._id = object_id
        client._objects.register(object_id, self)

    async def release(self) -> None:
        """Release this media object on the server."""
        await self._client.release(self._id)
