# AUTO-GENERATED from filters.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import Filter  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from kurento.core import FilterType  # noqa: E402


class GStreamerFilter(Filter):
    """A generic filter that allows injecting a single GStreamer element.

  The current implementation of GStreamerFilter only allows single elements to
  be injected; one cannot indicate more than one at the same time; use several
  GStreamerFilters if you need to inject more than one element into the
  pipeline.

  Note that usage of some popular GStreamer elements requires installation of
  additional packages. For example, overlay elements such as
  *timeoverlay* or *textoverlay* require installation of the
  **gstreamer1.0-x** package, which will also install the
  *Pango* rendering library.
    """
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
        command: str,
        filter_type: Optional[FilterType] = "AUTODETECT",
    ) -> "GStreamerFilter":
        """Create a :class:`GStreamerFilter`."""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        constructor_params["command"] = command
        if filter_type is not None:
            constructor_params["filterType"] = filter_type
        obj_id = await client.create("GStreamerFilter", constructor_params)
        return cls(client, obj_id)

    async def get_command(self) -> str:
        """String used to instantiate the GStreamer element, as in gst-launch (https://gstreamer.freedesktop.org/documentation/tools/gst-launch.html)."""
        return await self._client.invoke(self._id, "getCommand", {})

    async def set_element_property(
        self,
        property_name: str,
        property_value: str,
    ) -> None:
        """Provide a value to one of the GStreamer element's properties."""
        params: dict[str, Any] = {}
        params["propertyName"] = property_name
        params["propertyValue"] = property_value
        await self._client.invoke(self._id, "setElementProperty", params)
