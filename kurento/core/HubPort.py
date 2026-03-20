# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient
    from .abstracts.Hub import Hub

from .abstracts.MediaElement import MediaElement


class HubPort(MediaElement):
    """This :class:`MediaElement` specifies a connection with a :class:`Hub`"""
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        hub: Hub,
    ) -> "HubPort":
        """Creates a :class:`HubPort` for the given :class:`Hub`"""
        constructor_params: dict[str, Any] = {}
        constructor_params["hub"] = hub._id
        obj_id = await client.create("HubPort", constructor_params)
        return cls(client, obj_id)
