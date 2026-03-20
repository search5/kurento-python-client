# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Hub  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from kurento.core import HubPort  # noqa: E402


class AlphaBlending(Hub):
    """A :class:`Hub` that mixes the :attr:`MediaType.AUDIO` stream of its connected sources and constructs one output with :attr:`MediaType.VIDEO` streams of its connected sources into its sink"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "AlphaBlending":
        """Create for the given pipeline"""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("AlphaBlending", constructor_params)
        return cls(client, obj_id)

    async def set_master(
        self,
        source: HubPort,
        z_order: int,
    ) -> None:
        """Sets the source port that will be the master entry to the mixer"""
        params: dict[str, Any] = {}
        params["source"] = source
        params["zOrder"] = z_order
        await self._client.invoke(self._id, "setMaster", params)

    async def set_port_properties(
        self,
        relative_x: float,
        relative_y: float,
        z_order: int,
        relative_width: float,
        relative_height: float,
        port: HubPort,
    ) -> None:
        """Configure the blending mode of one port."""
        params: dict[str, Any] = {}
        params["relativeX"] = relative_x
        params["relativeY"] = relative_y
        params["zOrder"] = z_order
        params["relativeWidth"] = relative_width
        params["relativeHeight"] = relative_height
        params["port"] = port
        await self._client.invoke(self._id, "setPortProperties", params)
