# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import SessionEndpoint  # noqa: E402


class HttpEndpoint(SessionEndpoint):
    """Endpoint that enables Kurento to work as an HTTP server, allowing peer HTTP clients to access media."""
    async def get_url(
        self,
    ) -> str:
        """Obtains the URL associated to this endpoint"""
        return await self._client.invoke(self._id, "getUrl", {})
