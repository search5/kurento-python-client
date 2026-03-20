# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .abstracts.MediaObject import MediaObject
from .complexTypes.GstreamerDotDetails import GstreamerDotDetails


class MediaPipeline(MediaObject):
    """A pipeline is a container for a collection of :class:`MediaElements`.
It offers the methods needed to control the creation and connection of elements inside a certain pipeline.
    """
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
    ) -> "MediaPipeline":
        """Create a :class:`MediaPipeline`"""
        constructor_params: dict[str, Any] = {}
        obj_id = await client.create("MediaPipeline", constructor_params)
        return cls(client, obj_id)

    async def get_latency_stats(self) -> bool:
        """If statistics about pipeline latency are enabled for all mediaElements"""
        return await self._client.invoke(self._id, "getLatencyStats", {})

    async def set_latency_stats(self, latency_stats: bool) -> None:
        await self._client.invoke(self._id, "setLatencyStats", {"latencyStats": latency_stats})

    async def get_gstreamer_dot(
        self,
        details: Optional[GstreamerDotDetails] = None,
    ) -> str:
        """Returns a string in dot (graphviz) format that represents the gstreamer elements inside the pipeline"""
        params: dict[str, Any] = {}
        if details is not None:
            params["details"] = details
        return await self._client.invoke(self._id, "getGstreamerDot", params)

    async def dump_gstreamer_dot(
        self,
        details: Optional[GstreamerDotDetails] = None,
    ) -> None:
        """If GST_DEBUG_DUMP_DOT_DIR  environment variable is defined dumps in that directoy a file with the GStreamer dot of the pipeline"""
        params: dict[str, Any] = {}
        if details is not None:
            params["details"] = details
        await self._client.invoke(self._id, "dumpGstreamerDot", params)
