# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .MediaObject import MediaObject
from ..complexTypes.MediaType import MediaType
from ..complexTypes.ElementConnectionData import ElementConnectionData
from ..complexTypes.AudioCaps import AudioCaps
from ..complexTypes.VideoCaps import VideoCaps
from ..complexTypes.GstreamerDotDetails import GstreamerDotDetails


class MediaElement(MediaObject):
    """The basic building block of the media server, that can be interconnected inside a pipeline.

  A :class:`MediaElement` is a module that encapsulates a specific media
  capability, and that is able to exchange media with other MediaElements
  through an internal element called **pad**.

  A pad can be defined as an input or output interface. Input pads are called
  sinks, and it's where the media elements receive media from other media
  elements. Output interfaces are called sources, and it's the pad used by the
  media element to feed media to other media elements. There can be only one
  sink pad per media element. On the other hand, the number of source pads is
  unconstrained. This means that a certain media element can receive media only
  from one element at a time, while it can send media to many others. Pads are
  created on demand, when the connect method is invoked. When two media elements
  are connected, one media pad is created for each type of media connected. For
  example, if you connect AUDIO and VIDEO between two media elements, each one
  will need to create two new pads: one for AUDIO and one for VIDEO.

  When media elements are connected, it can be the case that the encoding
  required in both input and output pads is not the same, and thus it needs to
  be transcoded. This is something that is handled transparently by the
  MediaElement internals, but such transcoding has a toll in the form of a
  higher CPU load, so connecting MediaElements that need media encoded in
  different formats is something to consider as a high load operation. The event
  `MediaTranscodingStateChanged` allows to inform the client application of
  whether media transcoding is being enabled or not inside any MediaElement
  object.
    """
    async def get_encoder_bitrate(self) -> int:
        """Target video bitrate for media transcoding.

  The bitrate of a video has a direct impact on its perceived image quality.
  Higher bitrate means higher quality, but also a larger amount of bytes to
  transmit or store. Use this parameter to set the desired average bitrate in
  videos that are transcoded by the media server.

  This parameter is most useful for :class:`RecorderEndpoint` and
  :class:`RtpEndpoint`: when media is being transcoded (either for streaming
  or storing on disk), the resulting quality is directly controlled with this
  value.

  For :class:`WebRtcEndpoint`, this value should be left as default, as remote
  WebRTC receivers will already send feedback to inform the media server about
  what is the optimal bitrate to send.

  Setting a value will only work if done before the media starts to flow.

- Unit: bps (bits per second).
- Default: 300000 (300 kbps).
        """
        return await self._client.invoke(self._id, "getEncoderBitrate", {})

    async def set_encoder_bitrate(self, encoder_bitrate: int) -> None:
        await self._client.invoke(self._id, "setEncoderBitrate", {"encoderBitrate": encoder_bitrate})

    async def get_min_encoder_bitrate(self) -> int:
        """Minimum video bitrate for media transcoding.

  This parameter can be used to fine tune the automatic bitrate selection that
  normally takes place within elements that are able to dynamically change the
  encoding bitrate according to the conditions of the streaming, such as
  :class:`WebRtcEndpoint`.

  This should be left as default in most cases, given that remote WebRTC
  receivers already send feedback to inform the media server about what is the
  optimal bitrate to send. Otherwise, this parameter could be used for example
  to force a higher bitrate than what is being requested by receivers.

  Setting a value will only work if done before the media starts to flow.

- Unit: bps (bits per second).
- Default: 0.
        """
        return await self._client.invoke(self._id, "getMinEncoderBitrate", {})

    async def set_min_encoder_bitrate(self, min_encoder_bitrate: int) -> None:
        await self._client.invoke(self._id, "setMinEncoderBitrate", {"minEncoderBitrate": min_encoder_bitrate})

    async def get_max_encoder_bitrate(self) -> int:
        """Maximum video bitrate for media transcoding.

  This parameter can be used to fine tune the automatic bitrate selection that
  normally takes place within elements that are able to dynamically change the
  encoding bitrate according to the conditions of the streaming, such as
  :class:`WebRtcEndpoint`.

  This should be left as default in most cases, given that remote WebRTC
  receivers already send feedback to inform the media server about what is the
  optimal bitrate to send. Otherwise, this parameter could be used for example
  to limit the total bitrate that is handled by the server, by setting a low
  maximum output for all endpoints.

  This should be left as default in most cases, given that remote WebRTC
  receivers already send feedback to inform the media server about what is the
  optimal bitrate to send. Otherwise, this parameter could be used for example
  to limit the total bitrate that is handled by the server, by setting a low
  maximum output for all endpoints.

  Setting a value will only work if done before the media starts to flow.

- Unit: bps (bits per second).
- Default: 0.
- 0 = unlimited. Encoding performed with bitrate as requested by receivers.
        """
        return await self._client.invoke(self._id, "getMaxEncoderBitrate", {})

    async def set_max_encoder_bitrate(self, max_encoder_bitrate: int) -> None:
        await self._client.invoke(self._id, "setMaxEncoderBitrate", {"maxEncoderBitrate": max_encoder_bitrate})

    async def get_source_connections(
        self,
        media_type: Optional[MediaType] = None,
        description: Optional[str] = None,
    ) -> list[ElementConnectionData]:
        """Gets information about the sink pads of this media element.

  Since sink pads are the interface through which a media element gets it's
  media, whatever is connected to an element's sink pad is formally a source of
  media. Media can be filtered by type, or by the description given to the pad
  though which both elements are connected.
        """
        params: dict[str, Any] = {}
        if media_type is not None:
            params["mediaType"] = media_type
        if description is not None:
            params["description"] = description
        return await self._client.invoke(self._id, "getSourceConnections", params)

    async def get_sink_connections(
        self,
        media_type: Optional[MediaType] = None,
        description: Optional[str] = None,
    ) -> list[ElementConnectionData]:
        """Gets information about the source pads of this media element.

  Since source pads connect to other media element's sinks, this is formally the
  sink of media from the element's perspective. Media can be filtered by type,
  or by the description given to the pad though which both elements are
  connected.
        """
        params: dict[str, Any] = {}
        if media_type is not None:
            params["mediaType"] = media_type
        if description is not None:
            params["description"] = description
        return await self._client.invoke(self._id, "getSinkConnections", params)

    async def connect(
        self,
        sink: MediaElement,
        media_type: Optional[MediaType] = None,
        source_media_description: Optional[str] = None,
        sink_media_description: Optional[str] = None,
    ) -> None:
        """Connects two elements, with the media flowing from left to right.

  The element that invokes the connect will be the source of media, creating one
  sink pad for each type of media connected. The element given as parameter to
  the method will be the sink, and it will create one sink pad per media type
  connected.

  If otherwise not specified, all types of media are connected by default
  (AUDIO, VIDEO and DATA). It is recommended to connect the specific types of
  media if not all of them will be used. For this purpose, the connect method
  can be invoked more than once on the same two elements, but with different
  media types.

  The connection is unidirectional. If a bidirectional connection is desired,
  the position of the media elements must be inverted. For instance,
  webrtc1.connect(webrtc2) is connecting webrtc1 as source of webrtc2. In order
  to create a WebRTC one-2one conversation, the user would need to specify the
  connection on the other direction with webrtc2.connect(webrtc1).

  Even though one media element can have one sink pad per type of media, only
  one media element can be connected to another at a given time. If a media
  element is connected to another, the former will become the source of the sink
  media element, regardless whether there was another element connected or not.
        """
        params: dict[str, Any] = {}
        params["sink"] = sink._id
        if media_type is not None:
            params["mediaType"] = media_type
        if source_media_description is not None:
            params["sourceMediaDescription"] = source_media_description
        if sink_media_description is not None:
            params["sinkMediaDescription"] = sink_media_description
        await self._client.invoke(self._id, "connect", params)

    async def disconnect(
        self,
        sink: MediaElement,
        media_type: Optional[MediaType] = None,
        source_media_description: Optional[str] = None,
        sink_media_description: Optional[str] = None,
    ) -> None:
        """Disconnects two media elements. This will release the source pads of the source media element, and the sink pads of the sink media element."""
        params: dict[str, Any] = {}
        params["sink"] = sink._id
        if media_type is not None:
            params["mediaType"] = media_type
        if source_media_description is not None:
            params["sourceMediaDescription"] = source_media_description
        if sink_media_description is not None:
            params["sinkMediaDescription"] = sink_media_description
        await self._client.invoke(self._id, "disconnect", params)

    async def set_audio_format(
        self,
        caps: AudioCaps,
    ) -> None:
        """Set the type of data for the audio stream.

  MediaElements that do not support configuration of audio capabilities will
  throw a MEDIA_OBJECT_ILLEGAL_PARAM_ERROR exception.

  NOTE: This method is not implemented yet by the Media Server to do anything
  useful.
        """
        params: dict[str, Any] = {}
        params["caps"] = caps
        await self._client.invoke(self._id, "setAudioFormat", params)

    async def set_video_format(
        self,
        caps: VideoCaps,
    ) -> None:
        """Set the type of data for the video stream.

  MediaElements that do not support configuration of video capabilities will
  throw a MEDIA_OBJECT_ILLEGAL_PARAM_ERROR exception

  NOTE: This method is not implemented yet by the Media Server to do anything
  useful.
        """
        params: dict[str, Any] = {}
        params["caps"] = caps
        await self._client.invoke(self._id, "setVideoFormat", params)

    async def dump_gstreamer_dot(
        self,
        details: Optional[GstreamerDotDetails] = None,
    ) -> None:
        """If GST_DEBUG_DUMP_DOT_DIR  environment variable is defined dumps in that directoy a file with the GStreamer dot of the Media Element.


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

    async def get_gstreamer_dot(
        self,
        details: Optional[GstreamerDotDetails] = None,
    ) -> str:
        """Return a .dot file describing the topology of the media element.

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
        return await self._client.invoke(self._id, "getGstreamerDot", params)

    async def get_stats(
        self,
        media_type: Optional[MediaType] = None,
    ) -> dict:
        """Gets the statistics related to an endpoint. If no media type is specified, it returns statistics for all available types."""
        params: dict[str, Any] = {}
        if media_type is not None:
            params["mediaType"] = media_type
        return await self._client.invoke(self._id, "getStats", params)

    async def is_media_flowing_in(
        self,
        media_type: MediaType,
        sink_media_description: Optional[str] = "default",
    ) -> bool:
        """This method indicates whether the media element is receiving media of a certain type. The media sink pad can be identified individually, if needed. It is only supported for AUDIO and VIDEO types, raising a MEDIA_OBJECT_ILLEGAL_PARAM_ERROR otherwise. If the pad indicated does not exist, if will return false."""
        params: dict[str, Any] = {}
        params["mediaType"] = media_type
        if sink_media_description is not None:
            params["sinkMediaDescription"] = sink_media_description
        return await self._client.invoke(self._id, "isMediaFlowingIn", params)

    async def is_media_flowing_out(
        self,
        media_type: MediaType,
        source_media_description: Optional[str] = "default",
    ) -> bool:
        """This method indicates whether the media element is emitting media of a certain type. The media source pad can be identified individually, if needed. It is only supported for AUDIO and VIDEO types, raising a MEDIA_OBJECT_ILLEGAL_PARAM_ERROR otherwise. If the pad indicated does not exist, if will return false."""
        params: dict[str, Any] = {}
        params["mediaType"] = media_type
        if source_media_description is not None:
            params["sourceMediaDescription"] = source_media_description
        return await self._client.invoke(self._id, "isMediaFlowingOut", params)

    async def is_media_transcoding(
        self,
        media_type: MediaType,
        bin_name: Optional[str] = "default",
    ) -> bool:
        """Indicates whether this media element is actively transcoding between input and output pads. This operation is only supported for AUDIO and VIDEO media types, raising a MEDIA_OBJECT_ILLEGAL_PARAM_ERROR otherwise.
          The internal GStreamer processing bin can be indicated, if needed; if the bin doesn't exist, the return value will be FALSE.
        """
        params: dict[str, Any] = {}
        params["mediaType"] = media_type
        if bin_name is not None:
            params["binName"] = bin_name
        return await self._client.invoke(self._id, "isMediaTranscoding", params)

    async def on_element_connected(self, handler: Any) -> str:
        """Subscribe to :class:`ElementConnected` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "ElementConnected", handler)

    async def on_element_disconnected(self, handler: Any) -> str:
        """Subscribe to :class:`ElementDisconnected` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "ElementDisconnected", handler)

    async def on_media_flow_out_state_changed(self, handler: Any) -> str:
        """Subscribe to :class:`MediaFlowOutStateChanged` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "MediaFlowOutStateChanged", handler)

    async def on_media_flow_in_state_changed(self, handler: Any) -> str:
        """Subscribe to :class:`MediaFlowInStateChanged` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "MediaFlowInStateChanged", handler)

    async def on_media_transcoding_state_changed(self, handler: Any) -> str:
        """Subscribe to :class:`MediaTranscodingStateChanged` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "MediaTranscodingStateChanged", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
