"""Kurento 직렬화/역직렬화 레이어.

서버 응답의 raw 값을 Python 객체(RemoteClass 인스턴스, dataclass, Enum)로 변환하고,
Python 객체를 서버가 이해하는 JSON 값으로 변환합니다.
"""
from __future__ import annotations

import weakref
from dataclasses import asdict, fields, is_dataclass
from enum import Enum
from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

# ── 타입 레지스트리 ──
# 모듈 로드 시 자동 등록됨 (register_module 호출)

_remote_classes: dict[str, type] = {}
_complex_types: dict[str, type] = {}
_event_classes: dict[str, type] = {}


def register_module(module: Any) -> None:
    """생성된 모듈(core, elements, filters)의 타입을 레지스트리에 등록합니다."""
    import inspect

    for name, obj in inspect.getmembers(module, inspect.isclass):
        if name.startswith("_"):
            continue

        # _MediaObjectBase 상속 → remoteClass
        base_names = [c.__name__ for c in inspect.getmro(obj)]
        if "_MediaObjectBase" in base_names and name != "_MediaObjectBase":
            _remote_classes[name] = obj

        # dataclass + Event 계열
        elif is_dataclass(obj) and not isinstance(obj, type(Enum)):
            # 이벤트 클래스는 보통 source, timestampMillis 등의 필드를 가짐
            field_names = {f.name for f in fields(obj)}
            if "source" in field_names or "timestampMillis" in field_names:
                _event_classes[name] = obj
            else:
                _complex_types[name] = obj

        # Enum
        elif isinstance(obj, type) and issubclass(obj, Enum):
            _complex_types[name] = obj


# ── 객체 관리자 ──

class ObjectManager:
    """서버에서 생성된 RemoteObject를 추적하고 직렬화/역직렬화를 담당합니다."""

    def __init__(self, client: "KurentoClient") -> None:
        self._client = client
        self._objects: dict[str, weakref.ref] = {}

    def register(self, object_id: str, obj: Any) -> None:
        """생성된 객체를 등록합니다."""
        self._objects[object_id] = weakref.ref(obj, lambda ref: self._on_gc(object_id))

    def get(self, object_id: str) -> Optional[Any]:
        """object_id로 기존 객체를 조회합니다."""
        ref = self._objects.get(object_id)
        if ref is not None:
            obj = ref()
            if obj is not None:
                return obj
            # weakref가 죽었으면 정리
            del self._objects[object_id]
        return None

    def remove(self, object_id: str) -> None:
        """객체 등록 해제합니다."""
        self._objects.pop(object_id, None)

    def _on_gc(self, object_id: str) -> None:
        """weakref 콜백 — 파이썬 GC가 객체를 수거하면 서버에도 release 예약."""
        self._objects.pop(object_id, None)

    def wrap(self, object_id: str) -> Any:
        """object_id를 적절한 RemoteClass 인스턴스로 감쌉니다.

        이미 등록된 객체가 있으면 재사용하고,
        없으면 object_id에서 타입을 추론하여 새 인스턴스를 생성합니다.
        """
        existing = self.get(object_id)
        if existing is not None:
            return existing

        # object_id 형식: "uuid_kurento.TypeName" 또는 "parent_id/uuid_kurento.TypeName"
        type_name = _extract_type_from_id(object_id)
        cls = _remote_classes.get(type_name)

        if cls is None:
            # 알 수 없는 타입이면 기본 _MediaObjectBase 사용
            from kurento.core import _MediaObjectBase
            obj = _MediaObjectBase(self._client, object_id)
        else:
            obj = cls(self._client, object_id)

        self.register(object_id, obj)
        return obj


def _extract_type_from_id(object_id: str) -> str:
    """object_id에서 타입 이름을 추출합니다.

    예: "907cac3a_kurento.MediaPipeline" → "MediaPipeline"
    예: "907cac3a_kurento.MediaPipeline/403da25a_kurento.WebRtcEndpoint" → "WebRtcEndpoint"
    """
    # 마지막 세그먼트 사용 (parent/child 구조 대응)
    last_segment = object_id.rsplit("/", 1)[-1]
    # "uuid_kurento.TypeName" 에서 TypeName 추출
    if "." in last_segment:
        return last_segment.rsplit(".", 1)[-1]
    return last_segment


# ── 직렬화: Python → JSON ──

def serialize(value: Any) -> Any:
    """Python 객체를 서버에 전송 가능한 JSON 값으로 변환합니다."""
    if value is None:
        return None

    # RemoteClass → object_id 문자열
    if hasattr(value, "_id"):
        return value._id

    # Enum → 문자열
    if isinstance(value, Enum):
        return value.value

    # dataclass → dict
    if is_dataclass(value) and not isinstance(value, type):
        return {k: serialize(v) for k, v in asdict(value).items()}

    # list
    if isinstance(value, list):
        return [serialize(item) for item in value]

    # dict
    if isinstance(value, dict):
        return {k: serialize(v) for k, v in value.items()}

    # 기본 타입 (str, int, float, bool)
    return value


def deserialize(value: Any, type_hint: str, obj_manager: Optional[ObjectManager] = None) -> Any:
    """서버 응답 값을 Python 객체로 변환합니다.

    :param value: 서버에서 받은 raw 값
    :param type_hint: 기대하는 타입 이름 (kmd 타입 문자열)
    :param obj_manager: RemoteObject 복원용 ObjectManager
    """
    if value is None:
        return None

    # 리스트 타입
    if type_hint.endswith("[]"):
        element_type = type_hint[:-2]
        if isinstance(value, list):
            return [deserialize(item, element_type, obj_manager) for item in value]
        return value

    # Map 타입
    if "<>" in type_hint:
        return value

    # 기본 타입
    if type_hint in ("String", "str"):
        return str(value) if value is not None else None
    if type_hint in ("int", "int64"):
        return int(value) if value is not None else None
    if type_hint in ("float", "double"):
        return float(value) if value is not None else None
    if type_hint in ("boolean", "bool"):
        return bool(value) if value is not None else None
    if type_hint == "void":
        return None

    # Enum 타입
    enum_cls = _complex_types.get(type_hint)
    if enum_cls is not None and isinstance(enum_cls, type) and issubclass(enum_cls, Enum):
        try:
            return enum_cls(value)
        except (ValueError, KeyError):
            return value

    # dataclass (REGISTER) 타입
    dc_cls = _complex_types.get(type_hint)
    if dc_cls is not None and is_dataclass(dc_cls):
        if isinstance(value, dict):
            return _deserialize_dataclass(value, dc_cls, obj_manager)
        return value

    # RemoteClass 타입 → object_id를 인스턴스로 감싸기
    if type_hint in _remote_classes and obj_manager is not None:
        if isinstance(value, str):
            return obj_manager.wrap(value)
        return value

    return value


def _deserialize_dataclass(data: dict[str, Any], cls: type, obj_manager: Optional[ObjectManager]) -> Any:
    """dict를 dataclass 인스턴스로 변환합니다."""
    field_map = {f.name: f for f in fields(cls)}
    kwargs: dict[str, Any] = {}

    for name, field_info in field_map.items():
        if name in data:
            # 필드 타입 힌트에서 타입명 추출 시도
            kwargs[name] = data[name]
        elif hasattr(field_info, "default") and field_info.default is not field_info.default_factory:
            continue
        else:
            kwargs[name] = None

    try:
        return cls(**kwargs)
    except Exception:
        return data


def deserialize_event(event_type: str, event_data: dict[str, Any],
                      obj_manager: Optional[ObjectManager] = None) -> Any:
    """이벤트 데이터를 Event dataclass 인스턴스로 변환합니다."""
    cls = _event_classes.get(event_type)
    if cls is None:
        return event_data

    if is_dataclass(cls):
        return _deserialize_dataclass(event_data, cls, obj_manager)

    return event_data
