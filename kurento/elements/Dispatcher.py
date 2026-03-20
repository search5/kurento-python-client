# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Hub  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from kurento.core import HubPort  # noqa: E402


class Dispatcher(Hub):
    """A :class:`Hub` that allows routing between arbitrary port pairs"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "Dispatcher":
        """Create a :class:`Dispatcher` belonging to the given pipeline."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("Dispatcher", constructor_params)
        return cls(client, obj_id)

    async def connect(
        self,
        source: HubPort,
        sink: HubPort,
    ) -> None:
        """Connects each corresponding :class:`MediaType` of the given source port with the sink port."""
        params: dict[str, Any] = {}
        params["source"] = source
        params["sink"] = sink
        await self._client.invoke(self._id, "connect", params)
