# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient
    from .MediaPipeline import MediaPipeline

from .abstracts.MediaElement import MediaElement


class PassThrough(MediaElement):
    """This :class:`MediaElement` that just passes media through"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
    ) -> "PassThrough":
        """Builder for the :class:`PassThrough`"""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline._id
        obj_id = await client.create("PassThrough", constructor_params)
        return cls(client, obj_id)
