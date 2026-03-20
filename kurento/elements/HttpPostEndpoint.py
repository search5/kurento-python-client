# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .abstracts.HttpEndpoint import HttpEndpoint
from kurento.core import MediaPipeline  # noqa: E402


class HttpPostEndpoint(HttpEndpoint):
    """An :class:`HttpPostEndpoint` contains SINK pads for AUDIO and VIDEO, which provide access to an HTTP file upload function

   This type of endpoint provide unidirectional communications. Its MediaSource are accessed through the HTTP POST method.
    """
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
        disconnection_timeout: Optional[int] = 2,
        use_encoded_media: Optional[bool] = False,
    ) -> "HttpPostEndpoint":
        """Builder for the :class:`HttpPostEndpoint`."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        if disconnection_timeout is not None:
            constructor_params["disconnectionTimeout"] = disconnection_timeout
        if use_encoded_media is not None:
            constructor_params["useEncodedMedia"] = use_encoded_media
        obj_id = await client.create("HttpPostEndpoint", constructor_params)
        return cls(client, obj_id)

    async def on_end_of_stream(self, handler: Any) -> str:
        """Subscribe to :class:`EndOfStream` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "EndOfStream", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
