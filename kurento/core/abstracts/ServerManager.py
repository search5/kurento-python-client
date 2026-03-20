# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient
    from ..MediaPipeline import MediaPipeline

from .MediaObject import MediaObject
from ..complexTypes.ServerInfo import ServerInfo


class ServerManager(MediaObject):
    """This is a standalone object for managing the MediaServer"""
    async def get_info(self) -> ServerInfo:
        """Server information, version, modules, factories, etc"""
        return await self._client.invoke(self._id, "getInfo", {})

    async def get_pipelines(self) -> list[MediaPipeline]:
        """All the pipelines available in the server"""
        return await self._client.invoke(self._id, "getPipelines", {})

    async def get_sessions(self) -> list[str]:
        """All active sessions in the server"""
        return await self._client.invoke(self._id, "getSessions", {})

    async def get_metadata(self) -> str:
        """Metadata stored in the server"""
        return await self._client.invoke(self._id, "getMetadata", {})

    async def get_kmd(
        self,
        module_name: str,
    ) -> str:
        """Returns the kmd associated to a module"""
        params: dict[str, Any] = {}
        params["moduleName"] = module_name
        return await self._client.invoke(self._id, "getKmd", params)

    async def get_cpu_count(
        self,
    ) -> int:
        """Number of CPU cores that the media server can use.

  Linux processes can be configured to use only a subset of the cores that are
  available in the system, via the process affinity settings
  (**sched_setaffinity(2)**). With this method it is possible to
  know the number of cores that the media server can use in the machine where it
  is running.

  For example, it's possible to limit the core affinity inside a Docker
  container by running with a command such as
  *docker run --cpuset-cpus='0,1'*.

  Note that the return value represents the number of
  *logical* processing units available, i.e. CPU cores including
  Hyper-Threading.
        """
        return await self._client.invoke(self._id, "getCpuCount", {})

    async def get_used_cpu(
        self,
        interval: int,
    ) -> float:
        """Average CPU usage of the server.

  This method measures the average CPU usage of the media server during the
  requested interval. Normally you will want to choose an interval between 1000
  and 10000 ms.

  The returned value represents the global system CPU usage of the media server,
  as an average across all processing units (CPU cores).
        """
        params: dict[str, Any] = {}
        params["interval"] = interval
        return await self._client.invoke(self._id, "getUsedCpu", params)

    async def get_used_memory(
        self,
    ) -> int:
        """Returns the amount of memory that the server is using, in KiB"""
        return await self._client.invoke(self._id, "getUsedMemory", {})

    async def on_object_created(self, handler: Any) -> str:
        """Subscribe to :class:`ObjectCreated` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "ObjectCreated", handler)

    async def on_object_destroyed(self, handler: Any) -> str:
        """Subscribe to :class:`ObjectDestroyed` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "ObjectDestroyed", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
