# AUTO-GENERATED from filters.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Filter  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402


class FaceOverlayFilter(Filter):
    """FaceOverlayFilter interface. This type of :class:`Filter` detects faces in a video feed. The face is then overlaid with an image."""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "FaceOverlayFilter":
        """FaceOverlayFilter interface. This type of :class:`Filter` detects faces in a video feed. The face is then overlaid with an image."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        obj_id = await client.create("FaceOverlayFilter", constructor_params)
        return cls(client, obj_id)

    async def unset_overlayed_image(
        self,
    ) -> None:
        """Clear the image to be shown over each detected face. Stops overlaying the faces."""
        await self._client.invoke(self._id, "unsetOverlayedImage", {})

    async def set_overlayed_image(
        self,
        uri: str,
        offset_x_percent: float,
        offset_y_percent: float,
        width_percent: float,
        height_percent: float,
    ) -> None:
        """Sets the image to use as overlay on the detected faces."""
        params: dict[str, Any] = {}
        params["uri"] = uri
        params["offsetXPercent"] = offset_x_percent
        params["offsetYPercent"] = offset_y_percent
        params["widthPercent"] = width_percent
        params["heightPercent"] = height_percent
        await self._client.invoke(self._id, "setOverlayedImage", params)
