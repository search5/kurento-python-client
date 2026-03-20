# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .Endpoint import Endpoint


class SessionEndpoint(Endpoint):
    """All networked Endpoints that require to manage connection sessions with remote peers implement this interface."""
    async def on_media_session_terminated(self, handler: Any) -> str:
        """Subscribe to :class:`MediaSessionTerminated` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "MediaSessionTerminated", handler)

    async def on_media_session_started(self, handler: Any) -> str:
        """Subscribe to :class:`MediaSessionStarted` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "MediaSessionStarted", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
