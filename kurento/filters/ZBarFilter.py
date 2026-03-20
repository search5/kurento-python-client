# AUTO-GENERATED from filters.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Filter  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402


class ZBarFilter(Filter):
    """This filter detects QR codes in a video feed. When a code is found, the filter raises a :class:`CodeFound` event."""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "ZBarFilter":
        """Builder for the :class:`ZBarFilter`."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("ZBarFilter", constructor_params)
        return cls(client, obj_id)

    async def on_code_found(self, handler: Any) -> str:
        """Subscribe to :class:`CodeFound` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "CodeFound", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
