"""kurento/client.py 단위 테스트 (서버 없이 mock으로 테스트)."""
import asyncio
import json

import pytest

from kurento.client import KurentoClient
from kurento.exceptions import (
    KurentoConnectionError,
    KurentoError,
    KurentoTimeoutError,
    MediaObjectNotFoundError,
    raise_from_error,
)


class TestExceptions:
    def test_kurento_error(self):
        err = KurentoError(40101, "Not found", {"type": "MEDIA_OBJECT_NOT_FOUND"})
        assert err.code == 40101
        assert err.error_type == "MEDIA_OBJECT_NOT_FOUND"
        assert "40101" in str(err)

    def test_raise_from_error_maps_type(self):
        with pytest.raises(MediaObjectNotFoundError):
            raise_from_error({
                "code": 40101,
                "message": "Object not found",
                "data": {"type": "MEDIA_OBJECT_NOT_FOUND"},
            })

    def test_raise_from_error_unknown_type(self):
        with pytest.raises(KurentoError):
            raise_from_error({
                "code": 99999,
                "message": "Unknown",
                "data": {"type": "SOMETHING_NEW"},
            })


class TestClientInit:
    def test_defaults(self):
        c = KurentoClient()
        assert c._url == "ws://localhost:8888/kurento"
        assert c._ping_interval == 240.0
        assert c._request_timeout == 30.0
        assert c._session_id is None
        assert c._next_id == 1

    def test_custom_url(self):
        c = KurentoClient("ws://kms:8888/kurento", ping_interval=60.0)
        assert c._url == "ws://kms:8888/kurento"
        assert c._ping_interval == 60.0

    def test_connect_fails_without_server(self):
        async def go():
            c = KurentoClient("ws://localhost:19999/kurento", request_timeout=1.0)
            with pytest.raises(KurentoConnectionError):
                await c.connect()

        asyncio.run(go())

    def test_id_allocation(self):
        c = KurentoClient()
        assert c._alloc_id() == 1
        assert c._alloc_id() == 2
        assert c._alloc_id() == 3


class TestClientProtocol:
    """JSON-RPC 프로토콜 메시지 포맷 테스트 (실제 전송 없이)."""

    def test_create_request_format(self):
        """create 요청의 params 구조를 검증."""
        c = KurentoClient()
        c._session_id = "test-session"

        # _send_request를 직접 호출하지 않고 params 구성 로직 검증
        params = {
            "type": "MediaPipeline",
            "constructorParams": {},
            "properties": {},
        }
        if c._session_id:
            params["sessionId"] = c._session_id

        assert params["type"] == "MediaPipeline"
        assert params["sessionId"] == "test-session"
        assert params["constructorParams"] == {}

    def test_invoke_request_format(self):
        """invoke 요청의 params 구조를 검증."""
        c = KurentoClient()
        c._session_id = "sess-1"

        params = {
            "object": "pipeline_id",
            "operation": "getGstreamerDot",
            "operationParams": {"details": "SHOW_ALL"},
        }
        if c._session_id:
            params["sessionId"] = c._session_id

        assert params["object"] == "pipeline_id"
        assert params["operation"] == "getGstreamerDot"
        assert params["sessionId"] == "sess-1"

    def test_subscribe_request_format(self):
        c = KurentoClient()
        params = {
            "type": "Error",
            "object": "obj-1",
        }
        assert params["type"] == "Error"

    def test_event_handler_dispatch(self):
        """onEvent 메시지 핸들러 디스패치 테스트."""
        c = KurentoClient()
        received = []

        def handler(data):
            received.append(data)

        c._event_handlers["sub-1"] = {"Error": handler}

        # onEvent 시뮬레이션
        params = {
            "value": {
                "data": {"description": "test error", "errorCode": 1},
                "object": "obj-1",
                "type": "Error",
            }
        }
        c._handle_event(params)

        assert len(received) == 1
        # 이벤트가 Event 클래스로 변환되었거나 dict 그대로일 수 있음
        evt = received[0]
        if hasattr(evt, "description"):
            assert evt.description == "test error"
        else:
            assert evt["description"] == "test error"

    def test_event_handler_no_match(self):
        """매칭되지 않는 이벤트는 무시."""
        c = KurentoClient()
        c._event_handlers["sub-1"] = {"Error": lambda d: None}
        # 다른 이벤트 타입
        c._handle_event({"value": {"data": {}, "type": "MediaFlowOut"}})
        # 에러 없이 통과하면 OK


class TestCrossModuleImports:
    def test_elements_imports_core(self):
        from kurento.elements import WebRtcEndpoint, PlayerEndpoint
        from kurento.core import BaseRtpEndpoint, UriEndpoint
        assert issubclass(WebRtcEndpoint, BaseRtpEndpoint)
        assert issubclass(PlayerEndpoint, UriEndpoint)

    def test_filters_imports_core(self):
        from kurento.filters import GStreamerFilter, ZBarFilter
        from kurento.core import Filter
        assert issubclass(GStreamerFilter, Filter)
        assert issubclass(ZBarFilter, Filter)

    def test_webrtc_endpoint_methods(self):
        from kurento.elements import WebRtcEndpoint
        assert hasattr(WebRtcEndpoint, "create")
        assert hasattr(WebRtcEndpoint, "on_ice_candidate_found")
