"""Kurento Media Server 커스텀 예외 클래스."""
from __future__ import annotations

from typing import Any, Optional


class KurentoError(Exception):
    """Kurento JSON-RPC 에러 응답 기본 예외.

    :param code: 머신 파싱용 에러 코드.
    :param message: 서버 에러 메시지 (파싱 금지 — 내용이 바뀔 수 있음).
    :param data: 에러 부가 정보 (``type`` 필드 포함).
    """

    def __init__(self, code: int, message: str, data: Optional[dict[str, Any]] = None) -> None:
        self.code = code
        self.message = message
        self.data = data or {}
        self.error_type: str = self.data.get("type", "")
        super().__init__(f"[{self.code}] {self.error_type}: {self.message}")


# ── 40xxx: 일반 에러 ──

class MediaObjectNotFoundError(KurentoError):
    """40101 — 요청한 객체가 서버에 존재하지 않음."""


class InvalidSessionError(KurentoError):
    """40007 — 유효하지 않은 세션 ID."""


class SdpParseError(KurentoError):
    """40001 — SDP 파싱 실패."""


class SdpNegotiationError(KurentoError):
    """SDP 협상 관련 에러 (ALREADY_NEGOTIATED, PROCESS_OFFER_ERROR 등)."""


class MediaObjectIllegalParamError(KurentoError):
    """40004 — 잘못된 파라미터."""


# ── 에러 코드 → 예외 클래스 매핑 ──

_ERROR_TYPE_MAP: dict[str, type[KurentoError]] = {
    "MEDIA_OBJECT_NOT_FOUND": MediaObjectNotFoundError,
    "INVALID_SESSION": InvalidSessionError,
    "SDP_PARSE_ERROR": SdpParseError,
    "SDP_END_POINT_ALREADY_NEGOTIATED": SdpNegotiationError,
    "SDP_END_POINT_GENERATE_OFFER_ERROR": SdpNegotiationError,
    "SDP_END_POINT_PROCESS_OFFER_ERROR": SdpNegotiationError,
    "SDP_END_POINT_PROCESS_ANSWER_ERROR": SdpNegotiationError,
    "SDP_END_POINT_NOT_OFFER_GENERATED": SdpNegotiationError,
    "MEDIA_OBJECT_ILLEGAL_PARAM_ERROR": MediaObjectIllegalParamError,
}


def raise_from_error(error: dict[str, Any]) -> None:
    """JSON-RPC error 객체로부터 적절한 예외를 발생시킨다.

    :param error: ``{"code": ..., "message": ..., "data": {"type": ...}}``
    """
    code: int = error.get("code", 0)
    message: str = error.get("message", "Unknown error")
    data: dict[str, Any] = error.get("data", {})
    error_type: str = data.get("type", "")

    exc_cls = _ERROR_TYPE_MAP.get(error_type, KurentoError)
    raise exc_cls(code, message, data)


class KurentoConnectionError(Exception):
    """WebSocket 연결 실패 또는 끊김."""


class KurentoTimeoutError(Exception):
    """요청 응답 타임아웃."""


class KurentoReconnectError(Exception):
    """재연결 실패."""
