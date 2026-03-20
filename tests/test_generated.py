"""생성된 코드 구조 테스트."""
import inspect

from kurento.core import (
    AudioCaps,
    AudioCodec,
    BaseRtpEndpoint,
    ConnectionState,
    ElementConnectionData,
    Endpoint,
    Filter,
    GstreamerDotDetails,
    Hub,
    HubPort,
    MediaElement,
    MediaFlowState,
    MediaObject,
    MediaPipeline,
    MediaState,
    MediaType,
    PassThrough,
    RembParams,
    SdpEndpoint,
    ServerManager,
    SessionEndpoint,
    Stats,
    StatsType,
    Tag,
    UriEndpoint,
    UriEndpointState,
    VideoCaps,
    VideoCodec,
    _MediaObjectBase,
)


class TestEnums:
    def test_media_type_values(self):
        assert MediaType.AUDIO.value == "AUDIO"
        assert MediaType.VIDEO.value == "VIDEO"
        assert MediaType.DATA.value == "DATA"

    def test_connection_state(self):
        assert ConnectionState.CONNECTED.value == "CONNECTED"
        assert ConnectionState.DISCONNECTED.value == "DISCONNECTED"

    def test_media_flow_state(self):
        assert MediaFlowState.FLOWING.value == "FLOWING"
        assert MediaFlowState.NOT_FLOWING.value == "NOT_FLOWING"

    def test_gstreamer_dot_details(self):
        assert len(GstreamerDotDetails) == 7

    def test_video_codec(self):
        assert VideoCodec.H264.value == "H264"
        assert VideoCodec.VP8.value == "VP8"

    def test_uri_endpoint_state(self):
        assert UriEndpointState.START.value == "START"

    def test_stats_type(self):
        assert StatsType.inboundrtp.value == "inboundrtp"


class TestDataclasses:
    def test_tag(self):
        t = Tag(key="k", value="v")
        assert t.key == "k"
        assert t.value == "v"

    def test_audio_caps(self):
        ac = AudioCaps(codec=AudioCodec.OPUS, bitrate=48000)
        assert ac.codec == AudioCodec.OPUS

    def test_video_caps(self):
        from kurento.core import Fraction
        vc = VideoCaps(codec=VideoCodec.H264, framerate=Fraction(30, 1))
        assert vc.framerate.numerator == 30

    def test_element_connection_data(self):
        ecd = ElementConnectionData(
            source="src_id", sink="sink_id",
            type=MediaType.VIDEO,
            sourceDescription="", sinkDescription=""
        )
        assert ecd.type == MediaType.VIDEO

    def test_stats(self):
        s = Stats(id="s1", type=StatsType.element, timestampMillis=123456)
        assert s.id == "s1"

    def test_remb_params_defaults(self):
        rp = RembParams()
        assert rp.packetsRecvIntervalTop == 100
        assert rp.rembOnConnect == 300000


class TestClassHierarchy:
    def test_media_object_base(self):
        assert issubclass(MediaObject, _MediaObjectBase)

    def test_media_pipeline_extends_media_object(self):
        assert issubclass(MediaPipeline, MediaObject)

    def test_media_element_extends_media_object(self):
        assert issubclass(MediaElement, MediaObject)

    def test_filter_extends_media_element(self):
        assert issubclass(Filter, MediaElement)

    def test_endpoint_extends_media_element(self):
        assert issubclass(Endpoint, MediaElement)

    def test_session_endpoint_extends_endpoint(self):
        assert issubclass(SessionEndpoint, Endpoint)

    def test_sdp_endpoint_extends_session_endpoint(self):
        assert issubclass(SdpEndpoint, SessionEndpoint)

    def test_base_rtp_extends_sdp_endpoint(self):
        assert issubclass(BaseRtpEndpoint, SdpEndpoint)

    def test_hub_extends_media_object(self):
        assert issubclass(Hub, MediaObject)

    def test_hub_port_extends_media_element(self):
        assert issubclass(HubPort, MediaElement)

    def test_uri_endpoint_extends_endpoint(self):
        assert issubclass(UriEndpoint, Endpoint)


class TestMethodSignatures:
    def test_media_pipeline_has_create(self):
        assert hasattr(MediaPipeline, "create")
        assert inspect.iscoroutinefunction(MediaPipeline.create)

    def test_hub_port_has_create(self):
        assert hasattr(HubPort, "create")

    def test_pass_through_has_create(self):
        assert hasattr(PassThrough, "create")

    def test_media_object_has_tag_methods(self):
        assert hasattr(MediaObject, "add_tag")
        assert hasattr(MediaObject, "remove_tag")
        assert hasattr(MediaObject, "get_tag")
        assert hasattr(MediaObject, "get_tags")

    def test_media_element_has_connect(self):
        assert hasattr(MediaElement, "connect")
        assert hasattr(MediaElement, "disconnect")

    def test_sdp_endpoint_has_sdp_methods(self):
        assert hasattr(SdpEndpoint, "generate_offer")
        assert hasattr(SdpEndpoint, "process_offer")
        assert hasattr(SdpEndpoint, "process_answer")

    def test_property_getters(self):
        assert hasattr(MediaObject, "get_name")
        assert hasattr(MediaObject, "get_id")
        assert hasattr(MediaObject, "get_creation_time")

    def test_property_setters(self):
        assert hasattr(MediaObject, "set_name")
        assert hasattr(MediaPipeline, "set_latency_stats")

    def test_final_no_setter(self):
        # mediaPipeline, parent, id, creationTime are final → no setter
        assert not hasattr(MediaObject, "set_media_pipeline")
        assert not hasattr(MediaObject, "set_parent")
        assert not hasattr(MediaObject, "set_id")
        assert not hasattr(MediaObject, "set_creation_time")

    def test_readonly_no_setter(self):
        assert not hasattr(MediaObject, "set_children")
        assert not hasattr(ServerManager, "set_info")

    def test_server_manager_methods(self):
        assert hasattr(ServerManager, "get_kmd")
        assert hasattr(ServerManager, "get_cpu_count")
        assert hasattr(ServerManager, "get_used_cpu")
        assert hasattr(ServerManager, "get_used_memory")


class TestEventSubscription:
    def test_media_object_has_on_error(self):
        assert hasattr(MediaObject, "on_error")
        assert inspect.iscoroutinefunction(MediaObject.on_error)

    def test_server_manager_has_events(self):
        assert hasattr(ServerManager, "on_object_created")
        assert hasattr(ServerManager, "on_object_destroyed")

    def test_media_element_has_events(self):
        assert hasattr(MediaElement, "on_element_connected")
        assert hasattr(MediaElement, "on_element_disconnected")
        assert hasattr(MediaElement, "on_media_flow_out_state_changed")
        assert hasattr(MediaElement, "on_media_flow_in_state_changed")
        assert hasattr(MediaElement, "on_media_transcoding_state_changed")

    def test_base_rtp_has_events(self):
        assert hasattr(BaseRtpEndpoint, "on_media_state_changed")
        assert hasattr(BaseRtpEndpoint, "on_connection_state_changed")

    def test_session_endpoint_has_events(self):
        assert hasattr(SessionEndpoint, "on_media_session_terminated")
        assert hasattr(SessionEndpoint, "on_media_session_started")

    def test_unsubscribe(self):
        assert hasattr(MediaObject, "unsubscribe")
