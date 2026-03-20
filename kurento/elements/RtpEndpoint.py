# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from kurento.core import BaseRtpEndpoint  # noqa: E402
from kurento.core import MediaPipeline  # noqa: E402
from .complexTypes.SDES import SDES


class RtpEndpoint(BaseRtpEndpoint):
    """Endpoint that provides bidirectional content delivery capabilities through the
RTP or SRTP protocols.

  An :class:`RtpEndpoint` contains paired sink and source :class:`MediaPad`
  for audio and video. This endpoint inherits from :class:`BaseRtpEndpoint`.

  In order to establish RTP/SRTP communications, peers first engage in an SDP
  Offer/Answer negotiation process, where one of the peers (the offerer) sends
  an SDP Offer, while the other peer (the answerer) responds with an SDP Answer.
  This endpoint can work in both roles.

- **As offerer**: The negotiation process is initiated by the media server.

  - Kurento generates the SDP Offer through the ``generateOffer()`` method. This offer must then be sent to the remote peer (the answerer) through the signaling channel.
  - The remote peer process the SDP Offer, and generates an SDP Answer. This answer is then sent back to the media server.
  - Upon receiving the SDP Answer, this endpoint must process it with the ``processAnswer()`` method.

- **As answerer**: The negotiation process is initiated by the remote peer.

  - The remote peer, acting as offerer, generates an SDP Offer and sends it to this endpoint.
  - This endpoint processes the SDP Offer with the ``processOffer()`` method. The result of this method will be a string, containing an SDP Answer.
  - The SDP Answer must then be sent back to the offerer, so it can be processed by it.







  In case of unidirectional connections (i.e. only one peer is going to send
  media), the process is simpler, as only the sender needs to process an SDP
  Offer. On top of the information about media codecs and types, the SDP must
  contain the IP of the remote peer, and the port where it will be listening.
  This way, the SDP can be mangled without needing to go through the exchange
  process, as the receiving peer does not need to process any answer.

Bitrate management
~~~~~~~~~~~~~~~~~~

  Check the documentation of :class:`BaseRtpEndpoint` for detailed information
  about bitrate management.
    """
    @classmethod
    async def create(
        cls,
        client: "KurentoClient",
        media_pipeline: MediaPipeline,
        crypto: Optional[SDES] = None,
        use_ipv6: Optional[bool] = False,
    ) -> "RtpEndpoint":
        """Builder for the :class:`RtpEndpoint`"""
        constructor_params: dict[str, Any] = {}
        constructor_params["mediaPipeline"] = media_pipeline
        if crypto is not None:
            constructor_params["crypto"] = crypto
        if use_ipv6 is not None:
            constructor_params["useIpv6"] = use_ipv6
        obj_id = await client.create("RtpEndpoint", constructor_params)
        return cls(client, obj_id)

    async def on_on_key_soft_limit(self, handler: Any) -> str:
        """Subscribe to :class:`OnKeySoftLimit` event.

        :param handler: Callback invoked when the event fires.
        :returns: subscription_id for later unsubscription.
        """
        return await self._client.subscribe(self._id, "OnKeySoftLimit", handler)

    async def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from a previously subscribed event."""
        await self._client.unsubscribe(self._id, subscription_id)
