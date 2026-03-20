# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient
    from ..MediaPipeline import MediaPipeline

from .._MediaObjectBase import _MediaObjectBase
from ..complexTypes.Tag import Tag


class MediaObject(_MediaObjectBase):
    """Base interface used to manage capabilities common to all Kurento elements.

Properties
~~~~~~~~~~

- **id**: unique identifier assigned to this ``MediaObject`` at instantiation time. :class:`MediaPipeline` IDs are generated with a GUID followed by suffix ``_kurento.MediaPipeline``. :class:`MediaElement` IDs are also a GUID with suffix ``_kurento.{ElementType}`` and prefixed by parent's ID. *MediaPipeline ID example* ``907cac3a-809a-4bbe-a93e-ae7e944c5cae_kurento.MediaPipeline`` *MediaElement ID example* ``907cac3a-809a-4bbe-a93e-ae7e944c5cae_kurento.MediaPipeline/403da25a-805b-4cf1-8c55-f190588e6c9b_kurento.WebRtcEndpoint``
- **name**: free text intended to provide a friendly name for this ``MediaObject``. Its default value is the same as the ID.
- **tags**: key-value pairs intended for applications to associate metadata to this ``MediaObject`` instance.





Events
~~~~~~

- **:class:`Error`**: reports asynchronous error events. It is recommended to always subscribe a listener to this event, as regular error from the pipeline will be notified through it, instead of through an exception when invoking a method.
    """
    async def get_media_pipeline(self) -> MediaPipeline:
        """:class:`MediaPipeline` to which this ``MediaObject`` belongs. It returns itself when invoked for a pipeline object."""
        return await self._client.invoke(self._id, "getMediaPipeline", {})

    async def get_parent(self) -> MediaObject:
        """Parent of this ``MediaObject``.

  The parent of a :class:`Hub` or a :class:`MediaElement` is its
  :class:`MediaPipeline`. A :class:`MediaPipeline` has no parent, so this
  property will be null.
        """
        return await self._client.invoke(self._id, "getParent", {})

    async def get_id(self) -> str:
        """Unique identifier of this ``MediaObject``.

  It's a synthetic identifier composed by a GUID and
  ``MediaObject`` type. The ID is prefixed with the parent ID when the
  object has parent: *ID_parent/ID_media-object*.
        """
        return await self._client.invoke(self._id, "getId", {})

    async def get_children(self) -> list[MediaObject]:
        """Children of this ``MediaObject``."""
        return await self._client.invoke(self._id, "getChildren", {})

    async def get_name(self) -> str:
        """This ``MediaObject``'s name.

  This is just sugar to simplify developers' life debugging, it is not used
  internally for indexing nor identifying the objects. By default, it's the
  object's ID.
        """
        return await self._client.invoke(self._id, "getName", {})

    async def set_name(self, name: str) -> None:
        await self._client.invoke(self._id, "setName", {"name": name})

    async def get_send_tags_in_events(self) -> bool:
        """Flag activating or deactivating sending the element's tags in fired events."""
        return await self._client.invoke(self._id, "getSendTagsInEvents", {})

    async def set_send_tags_in_events(self, send_tags_in_events: bool) -> None:
        await self._client.invoke(self._id, "setSendTagsInEvents", {"sendTagsInEvents": send_tags_in_events})

    async def get_creation_time(self) -> int:
        """``MediaObject`` creation time in seconds since Epoch."""
        return await self._client.invoke(self._id, "getCreationTime", {})

    async def add_tag(
        self,
        key: str,
        value: str,
    ) -> None:
        """Adds a new tag to this ``MediaObject``.
If the tag is already present, it changes the value.
        """
        params: dict[str, Any] = {}
        params["key"] = key
        params["value"] = value
        await self._client.invoke(self._id, "addTag", params)

    async def remove_tag(
        self,
        key: str,
    ) -> None:
        """Removes an existing tag.
Exists silently with no error if tag is not defined.
        """
        params: dict[str, Any] = {}
        params["key"] = key
        await self._client.invoke(self._id, "removeTag", params)

    async def get_tag(
        self,
        key: str,
    ) -> str:
        """Returns the value of given tag, or MEDIA_OBJECT_TAG_KEY_NOT_FOUND if tag is not defined."""
        params: dict[str, Any] = {}
        params["key"] = key
        return await self._client.invoke(self._id, "getTag", params)

    async def get_tags(
        self,
    ) -> list[Tag]:
        """Returns all tags attached to this ``MediaObject``."""
        return await self._client.invoke(self._id, "getTags", {})

    async def on_error(self, handler: Any) -> str:
        """Subscribe to :class:`Error` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "Error", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
