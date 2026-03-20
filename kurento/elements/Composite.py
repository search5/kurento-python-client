# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Hub  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402


class Composite(Hub):
    """A :class:`Hub` that mixes the :attr:`MediaType.AUDIO` stream of its connected sources and constructs a grid with the :attr:`MediaType.VIDEO` streams of its connected sources into its sink"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
        width: Optional[int] = 800,
        height: Optional[int] = 600,
        framerate: Optional[int] = 15,
    ) -> "Composite":
        """Create for the given pipeline"""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        if width is not None:
            constructor_params["width"] = width
        if height is not None:
            constructor_params["height"] = height
        if framerate is not None:
            constructor_params["framerate"] = framerate
        obj_id = await client.create("Composite", constructor_params)
        return cls(client, obj_id)
