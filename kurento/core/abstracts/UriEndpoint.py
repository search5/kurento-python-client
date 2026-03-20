# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .Endpoint import Endpoint
from ..complexTypes.UriEndpointState import UriEndpointState


class UriEndpoint(Endpoint):
    """Interface for endpoints the require a URI to work.
An example of this, would be a :class:`PlayerEndpoint` whose URI property could be used to locate a file to stream.
    """
    async def get_uri(self) -> str:
        """The uri for this endpoint."""
        return await self._client.invoke(self._id, "getUri", {})

    async def get_state(self) -> UriEndpointState:
        """State of the endpoint"""
        return await self._client.invoke(self._id, "getState", {})

    async def pause(
        self,
    ) -> None:
        """Pauses the feed"""
        await self._client.invoke(self._id, "pause", {})

    async def stop(
        self,
    ) -> None:
        """Stops the feed"""
        await self._client.invoke(self._id, "stop", {})

    async def on_uri_endpoint_state_changed(self, handler: Any) -> str:
        """Subscribe to :class:`UriEndpointStateChanged` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "UriEndpointStateChanged", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
