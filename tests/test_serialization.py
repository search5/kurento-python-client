"""kurento/serialization.py 단위 테스트."""
from unittest.mock import MagicMock

from kurento.core import (
    AudioCaps,
    AudioCodec,
    ConnectionState,
    MediaType,
    RembParams,
    Tag,
    _MediaObjectBase,
    Error as ErrorEvent,
    RaiseBase,
)
from kurento.serialization import (
    ObjectManager,
    _extract_type_from_id,
    deserialize,
    deserialize_event,
    register_module,
    serialize,
    _remote_classes,
    _complex_types,
    _event_classes,
)


class TestTypeRegistry:
    def test_register_core_module(self):
        from kurento import core
        register_module(core)

        # remoteClasses
        assert "MediaObject" in _remote_classes
        assert "MediaPipeline" in _remote_classes
        assert "MediaElement" in _remote_classes

        # Enum complexTypes
        assert "MediaType" in _complex_types
        assert "ConnectionState" in _complex_types

        # dataclass complexTypes
        assert "Tag" in _complex_types

        # events
        assert "RaiseBase" in _event_classes or "Error" in _event_classes

    def test_register_elements_module(self):
        from kurento import elements
        register_module(elements)
        assert "WebRtcEndpoint" in _remote_classes
        assert "PlayerEndpoint" in _remote_classes


class TestSerialize:
    def test_none(self):
        assert serialize(None) is None

    def test_primitives(self):
        assert serialize("hello") == "hello"
        assert serialize(42) == 42
        assert serialize(3.14) == 3.14
        assert serialize(True) is True

    def test_enum(self):
        assert serialize(MediaType.AUDIO) == "AUDIO"
        assert serialize(ConnectionState.CONNECTED) == "CONNECTED"

    def test_dataclass(self):
        tag = Tag(key="env", value="test")
        result = serialize(tag)
        assert result == {"key": "env", "value": "test"}

    def test_remote_object(self):
        mock_client = MagicMock()
        mock_client._objects = ObjectManager(mock_client)
        obj = _MediaObjectBase(mock_client, "abc123_kurento.MediaPipeline")
        assert serialize(obj) == "abc123_kurento.MediaPipeline"

    def test_list(self):
        result = serialize([MediaType.AUDIO, MediaType.VIDEO])
        assert result == ["AUDIO", "VIDEO"]

    def test_dict(self):
        result = serialize({"type": MediaType.DATA, "count": 5})
        assert result == {"type": "DATA", "count": 5}

    def test_nested_dataclass(self):
        caps = AudioCaps(codec=AudioCodec.OPUS, bitrate=48000)
        result = serialize(caps)
        assert result == {"codec": "OPUS", "bitrate": 48000}


class TestDeserialize:
    def test_primitives(self):
        assert deserialize("hello", "String") == "hello"
        assert deserialize(42, "int") == 42
        assert deserialize(3.14, "float") == 3.14
        assert deserialize(True, "boolean") is True

    def test_none(self):
        assert deserialize(None, "String") is None

    def test_void(self):
        assert deserialize(None, "void") is None

    def test_enum(self):
        from kurento import core
        register_module(core)

        result = deserialize("AUDIO", "MediaType")
        assert result == MediaType.AUDIO

    def test_enum_invalid(self):
        result = deserialize("UNKNOWN_VALUE", "MediaType")
        assert result == "UNKNOWN_VALUE"

    def test_dataclass(self):
        from kurento import core
        register_module(core)

        result = deserialize({"key": "env", "value": "prod"}, "Tag")
        assert isinstance(result, Tag)
        assert result.key == "env"
        assert result.value == "prod"

    def test_list(self):
        result = deserialize(["AUDIO", "VIDEO"], "String[]")
        assert result == ["AUDIO", "VIDEO"]

    def test_remote_object_wrap(self):
        from kurento import core
        register_module(core)

        mock_client = MagicMock()
        obj_manager = ObjectManager(mock_client)

        result = deserialize(
            "uuid_kurento.MediaPipeline",
            "MediaPipeline",
            obj_manager,
        )
        assert hasattr(result, "_id")
        assert result._id == "uuid_kurento.MediaPipeline"


class TestDeserializeEvent:
    def test_unknown_event(self):
        data = {"foo": "bar"}
        result = deserialize_event("UnknownEvent", data)
        assert result == data

    def test_known_event(self):
        from kurento import core
        register_module(core)

        if "Error" in _event_classes:
            data = {
                "source": "obj1",
                "timestampMillis": "12345",
                "tags": [],
                "description": "test error",
                "errorCode": 1,
                "type": "ERROR",
            }
            result = deserialize_event("Error", data)
            assert hasattr(result, "description")


class TestExtractTypeFromId:
    def test_simple(self):
        assert _extract_type_from_id("907cac3a_kurento.MediaPipeline") == "MediaPipeline"

    def test_nested(self):
        result = _extract_type_from_id(
            "907cac3a_kurento.MediaPipeline/403da25a_kurento.WebRtcEndpoint"
        )
        assert result == "WebRtcEndpoint"

    def test_no_dot(self):
        assert _extract_type_from_id("some_random_id") == "some_random_id"


class TestObjectManager:
    def test_register_and_get(self):
        mock_client = MagicMock()
        mock_client._objects = ObjectManager(mock_client)
        mgr = mock_client._objects

        obj = _MediaObjectBase(mock_client, "id1_kurento.MediaPipeline")
        # __init__에서 자동 등록됨
        found = mgr.get("id1_kurento.MediaPipeline")
        assert found is obj

    def test_get_missing(self):
        mock_client = MagicMock()
        mgr = ObjectManager(mock_client)
        assert mgr.get("nonexistent") is None

    def test_remove(self):
        mock_client = MagicMock()
        mock_client._objects = ObjectManager(mock_client)
        mgr = mock_client._objects

        obj = _MediaObjectBase(mock_client, "id1_kurento.X")
        mgr.remove("id1_kurento.X")
        assert mgr.get("id1_kurento.X") is None

    def test_wrap_creates_correct_type(self):
        from kurento import core
        register_module(core)

        mock_client = MagicMock()
        mock_client._objects = ObjectManager(mock_client)
        mgr = mock_client._objects

        obj = mgr.wrap("uuid_kurento.MediaPipeline")
        from kurento.core import MediaPipeline
        assert isinstance(obj, MediaPipeline)

    def test_wrap_reuses_existing(self):
        mock_client = MagicMock()
        mock_client._objects = ObjectManager(mock_client)
        mgr = mock_client._objects

        obj1 = _MediaObjectBase(mock_client, "id1_kurento.X")
        obj2 = mgr.wrap("id1_kurento.X")
        assert obj1 is obj2

    def test_looks_like_object_id(self):
        from kurento.client import KurentoClient
        assert KurentoClient._looks_like_object_id("uuid_kurento.MediaPipeline")
        assert KurentoClient._looks_like_object_id("a/b_kurento.X")
        assert not KurentoClient._looks_like_object_id("plain_string")
        assert not KurentoClient._looks_like_object_id("v=0\r\no=- ...")
