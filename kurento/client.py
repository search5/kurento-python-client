"""Kurento Media Server WebSocket + JSON-RPC 2.0 클라이언트."""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Callable, Optional

import websockets
from websockets.asyncio.client import ClientConnection

from kurento.exceptions import (
    KurentoConnectionError,
    KurentoReconnectError,
    KurentoTimeoutError,
    raise_from_error,
)
from kurento.serialization import (
    ObjectManager,
    deserialize_event,
    register_module,
    serialize,
)

logger = logging.getLogger("kurento.client")


class KurentoClient:
    """Kurento Media Server 비동기 클라이언트.

    사용 예::

        async with KurentoClient("ws://localhost:8888/kurento") as client:
            pipeline = await MediaPipeline.create(client)
            endpoint = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
            children = await pipeline.get_children()   # list[MediaObject]
            await pipeline.release()
    """

    def __init__(
        self,
        url: str = "ws://localhost:8888/kurento",
        *,
        ping_interval: float = 240.0,
        request_timeout: float = 30.0,
    ) -> None:
        self._url = url
        self._ping_interval = ping_interval
        self._request_timeout = request_timeout

        self._ws: Optional[ClientConnection] = None
        self._next_id: int = 1
        self._session_id: Optional[str] = None
        self._pending: dict[int, asyncio.Future[Any]] = {}
        self._event_handlers: dict[str, dict[str, Callable[..., Any]]] = {}
        self._recv_task: Optional[asyncio.Task[None]] = None
        self._ping_task: Optional[asyncio.Task[None]] = None
        self._objects = ObjectManager(self)
        self._modules_registered = False

    def _ensure_modules_registered(self) -> None:
        """생성된 모듈의 타입을 레지스트리에 등록합니다 (최초 1회)."""
        if self._modules_registered:
            return
        self._modules_registered = True
        try:
            from kurento import core
            register_module(core)
        except ImportError:
            pass
        try:
            from kurento import elements
            register_module(elements)
        except ImportError:
            pass
        try:
            from kurento import filters
            register_module(filters)
        except ImportError:
            pass

    # ── context manager ──

    async def __aenter__(self) -> "KurentoClient":
        await self.connect()
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    # ── 연결 관리 ──

    async def connect(self) -> None:
        """WebSocket 연결을 수립합니다."""
        self._ensure_modules_registered()
        try:
            self._ws = await websockets.connect(self._url)
        except Exception as e:
            raise KurentoConnectionError(f"Failed to connect to {self._url}: {e}") from e

        self._recv_task = asyncio.create_task(self._recv_loop(), name="kurento-recv")
        self._ping_task = asyncio.create_task(self._ping_loop(), name="kurento-ping")
        logger.info("Connected to %s", self._url)

    async def close(self) -> None:
        """연결을 종료하고 리소스를 정리합니다."""
        if self._ping_task and not self._ping_task.done():
            self._ping_task.cancel()
        if self._recv_task and not self._recv_task.done():
            self._recv_task.cancel()

        if self._ws:
            await self._ws.close()
            self._ws = None

        for fut in self._pending.values():
            if not fut.done():
                fut.cancel()
        self._pending.clear()
        self._session_id = None
        logger.info("Disconnected")

    async def reconnect(self, session_id: Optional[str] = None) -> None:
        """기존 세션으로 재연결을 시도합니다.

        :param session_id: 복구할 세션 ID. ``None``이면 마지막 세션을 사용합니다.
        """
        sid = session_id or self._session_id
        await self.close()
        await self.connect()

        if sid:
            try:
                result = await self._send_request("connect", {"sessionId": sid})
                self._session_id = result.get("sessionId", sid)
                logger.info("Reconnected to session %s", self._session_id)
                return
            except Exception:
                logger.warning("Session reconnect failed for %s, starting new session", sid)

        try:
            await self._send_request("connect", {})
        except Exception as e:
            raise KurentoReconnectError(f"Reconnect failed: {e}") from e

    # ── JSON-RPC 메서드 ──

    async def create(self, type_name: str, constructor_params: dict[str, Any]) -> str:
        """서버에 MediaObject를 생성합니다.

        :param type_name: 생성할 타입 이름 (예: ``"MediaPipeline"``)
        :param constructor_params: 생성자 파라미터 dict
        :returns: 생성된 객체의 object_id
        """
        # 파라미터 직렬화 (RemoteObject → id, Enum → value 등)
        serialized_params = serialize(constructor_params)

        params: dict[str, Any] = {
            "type": type_name,
            "constructorParams": serialized_params,
            "properties": {},
        }
        if self._session_id:
            params["sessionId"] = self._session_id

        result = await self._send_request("create", params)

        if "sessionId" in result:
            self._session_id = result["sessionId"]

        return result["value"]

    async def invoke(self, object_id: str, operation: str, operation_params: dict[str, Any]) -> Any:
        """객체의 메서드를 호출합니다.

        :param object_id: 대상 객체 ID
        :param operation: 호출할 메서드 이름
        :param operation_params: 메서드 파라미터
        :returns: 서버 응답값. RemoteClass 타입이면 자동으로 인스턴스로 변환됩니다.
        """
        serialized_params = serialize(operation_params)

        params: dict[str, Any] = {
            "object": object_id,
            "operation": operation,
            "operationParams": serialized_params,
        }
        if self._session_id:
            params["sessionId"] = self._session_id

        result = await self._send_request("invoke", params)
        raw_value = result.get("value")

        # 반환값이 object_id 문자열이면 RemoteObject로 감싸기
        if isinstance(raw_value, str) and self._looks_like_object_id(raw_value):
            return self._objects.wrap(raw_value)

        # 반환값이 object_id 리스트이면 각각 감싸기
        if isinstance(raw_value, list) and raw_value and all(
            isinstance(v, str) and self._looks_like_object_id(v) for v in raw_value
        ):
            return [self._objects.wrap(v) for v in raw_value]

        return raw_value

    async def release(self, object_id: str) -> None:
        """객체의 자원을 해제합니다."""
        params: dict[str, Any] = {"object": object_id}
        if self._session_id:
            params["sessionId"] = self._session_id

        await self._send_request("release", params)
        self._objects.remove(object_id)

    async def subscribe(self, object_id: str, event_type: str, handler: Callable[..., Any]) -> str:
        """이벤트를 구독합니다.

        :param object_id: 대상 객체 ID
        :param event_type: 이벤트 타입 이름 (예: ``"Error"``)
        :param handler: 이벤트 발생 시 호출될 콜백 (동기/비동기 모두 가능)
        :returns: subscription_id
        """
        params: dict[str, Any] = {
            "type": event_type,
            "object": object_id,
        }
        if self._session_id:
            params["sessionId"] = self._session_id

        result = await self._send_request("subscribe", params)
        subscription_id: str = result["value"]

        if subscription_id not in self._event_handlers:
            self._event_handlers[subscription_id] = {}
        self._event_handlers[subscription_id][event_type] = handler

        logger.debug("Subscribed %s to %s on %s", subscription_id, event_type, object_id)
        return subscription_id

    async def unsubscribe(self, object_id: str, subscription_id: str) -> None:
        """이벤트 구독을 해제합니다."""
        params: dict[str, Any] = {
            "subscription": subscription_id,
            "object": object_id,
        }
        if self._session_id:
            params["sessionId"] = self._session_id

        await self._send_request("unsubscribe", params)
        self._event_handlers.pop(subscription_id, None)

    async def describe(self, object_id: str) -> dict[str, Any]:
        """객체 정보를 조회합니다 (재연결 시 유용)."""
        params: dict[str, Any] = {"object": object_id}
        if self._session_id:
            params["sessionId"] = self._session_id

        return await self._send_request("describe", params)

    async def ping(self) -> None:
        """서버에 ping을 보냅니다."""
        params: dict[str, Any] = {"interval": int(self._ping_interval * 1000)}
        await self._send_request("ping", params)

    # ── 내부 구현 ──

    @staticmethod
    def _looks_like_object_id(value: str) -> bool:
        """문자열이 Kurento object_id 형식인지 간이 판별합니다.

        형식 예: ``"907cac3a-..._kurento.MediaPipeline"``
        """
        return "_kurento." in value or "_kurento/" in value

    def _alloc_id(self) -> int:
        rid = self._next_id
        self._next_id += 1
        return rid

    async def _send_request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        """JSON-RPC 요청을 전송하고 응답을 기다립니다."""
        if not self._ws:
            raise KurentoConnectionError("Not connected")

        rid = self._alloc_id()
        request = {
            "jsonrpc": "2.0",
            "id": rid,
            "method": method,
            "params": params,
        }

        loop = asyncio.get_running_loop()
        future: asyncio.Future[Any] = loop.create_future()
        self._pending[rid] = future

        try:
            await self._ws.send(json.dumps(request))
            logger.debug("→ %s id=%d", method, rid)
        except Exception as e:
            self._pending.pop(rid, None)
            raise KurentoConnectionError(f"Send failed: {e}") from e

        try:
            result = await asyncio.wait_for(future, timeout=self._request_timeout)
        except asyncio.TimeoutError:
            self._pending.pop(rid, None)
            raise KurentoTimeoutError(
                f"Request {method} id={rid} timed out after {self._request_timeout}s"
            )

        return result

    async def _recv_loop(self) -> None:
        """수신 루프: 응답 매핑 + onEvent 처리."""
        assert self._ws is not None
        try:
            async for raw in self._ws:
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    logger.warning("Invalid JSON received: %s", raw[:200])
                    continue

                if msg.get("method") == "onEvent":
                    self._handle_event(msg.get("params", {}))
                    continue

                rid = msg.get("id")
                if rid is None:
                    logger.warning("Message without id: %s", msg)
                    continue

                future = self._pending.pop(rid, None)
                if future is None or future.done():
                    logger.warning("No pending future for id=%d", rid)
                    continue

                if "error" in msg:
                    try:
                        raise_from_error(msg["error"])
                    except Exception as e:
                        future.set_exception(e)
                else:
                    future.set_result(msg.get("result", {}))

        except websockets.ConnectionClosed:
            logger.warning("WebSocket connection closed")
        except asyncio.CancelledError:
            pass
        except Exception:
            logger.exception("Unexpected error in recv loop")

    def _handle_event(self, params: dict[str, Any]) -> None:
        """onEvent 메시지를 처리합니다."""
        value = params.get("value", {})
        event_data = value.get("data", {})
        event_type = value.get("type", "")

        # 이벤트 데이터를 Event 클래스 인스턴스로 변환
        event_obj = deserialize_event(event_type, event_data, self._objects)

        for sub_id, handlers in self._event_handlers.items():
            handler = handlers.get(event_type)
            if handler is not None:
                try:
                    result = handler(event_obj)
                    if asyncio.iscoroutine(result):
                        asyncio.create_task(result)
                except Exception:
                    logger.exception("Event handler error for %s", event_type)

    async def _ping_loop(self) -> None:
        """주기적으로 ping을 전송합니다."""
        try:
            while True:
                await asyncio.sleep(self._ping_interval)
                try:
                    await self.ping()
                    logger.debug("Ping OK")
                except Exception:
                    logger.warning("Ping failed")
        except asyncio.CancelledError:
            pass
