# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Hub  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from kurento.core import HubPort  # noqa: E402


class DispatcherOneToMany(Hub):
    """A :class:`Hub` that sends a given source to all the connected sinks"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "DispatcherOneToMany":
        """Create a :class:`DispatcherOneToMany` belonging to the given pipeline."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("DispatcherOneToMany", constructor_params)
        return cls(client, obj_id)

    async def set_source(
        self,
        source: HubPort,
    ) -> None:
        """Sets the source port that will be connected to the sinks of every :class:`HubPort` of the dispatcher"""
        params: dict[str, Any] = {}
        params["source"] = source
        await self._client.invoke(self._id, "setSource", params)

    async def remove_source(
        self,
    ) -> None:
        """Remove the source port and stop the media pipeline."""
        await self._client.invoke(self._id, "removeSource", {})
