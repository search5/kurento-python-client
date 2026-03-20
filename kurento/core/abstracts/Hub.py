# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .MediaObject import MediaObject
from ..complexTypes.GstreamerDotDetails import GstreamerDotDetails


class Hub(MediaObject):
    """A Hub is a routing :class:`MediaObject`.
It connects several :class:`endpoints ` together
    """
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
        """If GST_DEBUG_DUMP_DOT_DIR  environment variable is defined dumps in that directoy a file with the GStreamer dot of the Hub.


The element can be queried for certain type of data:

- SHOW_ALL: default value
- SHOW_CAPS_DETAILS
- SHOW_FULL_PARAMS
- SHOW_MEDIA_TYPE
- SHOW_NON_DEFAULT_PARAMS
- SHOW_STATES
- SHOW_VERBOSE
        """
        params: dict[str, Any] = {}
        if details is not None:
            params["details"] = details
        await self._client.invoke(self._id, "dumpGstreamerDot", params)
