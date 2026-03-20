# AUTO-GENERATED from filters.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Filter  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402


class ImageOverlayFilter(Filter):
    """ImageOverlayFilter interface. This type of :class:`Filter` draws an image in a configured position over a video feed."""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "ImageOverlayFilter":
        """ImageOverlayFilter interface. This type of :class:`Filter` draws an image in a configured position over a video feed."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("ImageOverlayFilter", constructor_params)
        return cls(client, obj_id)

    async def remove_image(
        self,
        id: str,
    ) -> None:
        """Remove the image with the given ID."""
        params: dict[str, Any] = {}
        params["id"] = id
        await self._client.invoke(self._id, "removeImage", params)

    async def add_image(
        self,
        id: str,
        uri: str,
        offset_x_percent: float,
        offset_y_percent: float,
        width_percent: float,
        height_percent: float,
        keep_aspect_ratio: bool,
        center: bool,
    ) -> None:
        """Add an image to be used as overlay."""
        params: dict[str, Any] = {}
        params["id"] = id
        params["uri"] = uri
        params["offsetXPercent"] = offset_x_percent
        params["offsetYPercent"] = offset_y_percent
        params["widthPercent"] = width_percent
        params["heightPercent"] = height_percent
        params["keepAspectRatio"] = keep_aspect_ratio
        params["center"] = center
        await self._client.invoke(self._id, "addImage", params)
