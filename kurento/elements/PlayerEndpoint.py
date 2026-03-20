# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import UriEndpoint  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from .complexTypes.VideoInfo import VideoInfo


class PlayerEndpoint(UriEndpoint):
    """Retrieves content from external sources.

  PlayerEndpoint will access the given resource, read all available data, and
  inject it into Kurento. Once this is is done, the injected video or audio will
  be available for passing through any other Filter or Endpoint to which the
  PlayerEndpoint gets connected.

  The source can provide either seekable or non-seekable media; this will
  dictate whether the PlayerEndpoint is able (or not) to seek through the file,
  for example to jump to any given timestamp.

The **Source URI** supports these formats:

- File: A file path that will be read from the local file system. Example:

  - ``file:/  - HTTP: Any file available in an HTTP server. Examples:    - http(s)://host/path/to/file``
  - ``http(s)://username:password@host:port/path/to/file``

- RTSP: Typically used to capture a feed from an IP Camera. Examples:

  - ``rtsp://host``
  - ``rtsp://username:password@host:port/path/to/file?key=value&key=value``

- **NOTE: Special characters must be `URL-encoded <https://en.wikipedia.org/wiki/Query_string#URL_encoding>`_ in ``username`` and ``password`` fields.**







  Note that
  **PlayerEndpoint requires read permissions to the source**
  ; otherwise, the media server won't be able to retrieve any data, and an
  :class:`Error` will be fired. Make sure your application subscribes to this
  event, otherwise troubleshooting issues will be difficult.

The list of valid operations is:

- **``play``** : Starts streaming media. If invoked after pause, it will resume playback.
- **``stop``** : Stops streaming media. If play is invoked afterwards, the file will be streamed from the beginning.
- **``pause``** : Pauses media streaming. Play must be invoked in order to resume playback.
- **``seek``** : If the source supports seeking to a different time position, then the PlayerEndpoint can:

  - **``setPosition``** : Allows to set the position in the file.
  - **``getPosition``** : Returns the current position being streamed.






Events fired
~~~~~~~~~~~~

- **EndOfStreamEvent**: If the file is streamed completely.
    """
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
        uri: str,
        use_encoded_media: Optional[bool] = False,
        network_cache: Optional[int] = 2000,
    ) -> "PlayerEndpoint":
        """Create a PlayerEndpoint"""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        constructor_params["uri"] = uri
        if use_encoded_media is not None:
            constructor_params["useEncodedMedia"] = use_encoded_media
        if network_cache is not None:
            constructor_params["networkCache"] = network_cache
        obj_id = await client.create("PlayerEndpoint", constructor_params)
        return cls(client, obj_id)

    async def get_video_info(self) -> VideoInfo:
        """Returns info about the source being played"""
        return await self._client.invoke(self._id, "getVideoInfo", {})

    async def get_element_gstreamer_dot(self) -> str:
        """Returns the GStreamer DOT string for this element's private pipeline"""
        return await self._client.invoke(self._id, "getElementGstreamerDot", {})

    async def get_position(self) -> int:
        """Get or set the actual position of the video in ms. .. note:: Setting the position only works for seekable videos"""
        return await self._client.invoke(self._id, "getPosition", {})

    async def set_position(self, position: int) -> None:
        await self._client.invoke(self._id, "setPosition", {"position": position})

    async def play(
        self,
    ) -> None:
        """Starts reproducing the media, sending it to the :class:`MediaSource`. If the endpoint

          has been connected to other endpoints, those will start receiving media.
        """
        await self._client.invoke(self._id, "play", {})

    async def on_end_of_stream(self, handler: Any) -> str:
        """Subscribe to :class:`EndOfStream` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "EndOfStream", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
