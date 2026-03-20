# AUTO-GENERATED from core.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kurento.client import KurentoClient

from .SessionEndpoint import SessionEndpoint
from ..complexTypes.OfferOptions import OfferOptions


class SdpEndpoint(SessionEndpoint):
    """Interface implemented by Endpoints that require an SDP Offer/Answer negotiation in order to configure a media session.

Functionality provided by this API:

- Generate SDP offers.
- Process SDP offers.
- Configure SDP related params.
    """
    async def get_max_audio_recv_bandwidth(self) -> int:
        """Maximum inbound bitrate requested by this endpoint. Signaled to compatible
WebRTC and RTP senders as part of Kurento's REMB bandwidth estimations, and also
as an SDP bitrate attribute (``b=AS:{value}``, see
RFC 8866 Section 5.8. Bandwidth Information) in *sendrecv* and *recvonly* SDP Offers.

- Unit: kbps (kilobits per second).
- Default: 0 (unlimited).
        """
        return await self._client.invoke(self._id, "getMaxAudioRecvBandwidth", {})

    async def set_max_audio_recv_bandwidth(self, max_audio_recv_bandwidth: int) -> None:
        await self._client.invoke(self._id, "setMaxAudioRecvBandwidth", {"maxAudioRecvBandwidth": max_audio_recv_bandwidth})

    async def get_max_video_recv_bandwidth(self) -> int:
        """Maximum inbound bitrate requested by this endpoint. Signaled to compatible
WebRTC and RTP senders as part of Kurento's REMB bandwidth estimations, and also
as an SDP bitrate attribute (``b=AS:{value}``, see
RFC 8866 Section 5.8. Bandwidth Information) in *sendrecv* and *recvonly* SDP Offers.

- Unit: kbps (kilobits per second).
- Default: 0 (unlimited).
        """
        return await self._client.invoke(self._id, "getMaxVideoRecvBandwidth", {})

    async def set_max_video_recv_bandwidth(self, max_video_recv_bandwidth: int) -> None:
        await self._client.invoke(self._id, "setMaxVideoRecvBandwidth", {"maxVideoRecvBandwidth": max_video_recv_bandwidth})

    async def generate_offer(
        self,
        options: Optional[OfferOptions] = None,
    ) -> str:
        """Generates an SDP offer with media capabilities of the Endpoint.
Throws:

- SDP_END_POINT_ALREADY_NEGOTIATED If the endpoint is already negotiated.
- SDP_END_POINT_GENERATE_OFFER_ERROR if the generated offer is empty. This is most likely due to an internal error.
        """
        params: dict[str, Any] = {}
        if options is not None:
            params["options"] = options
        return await self._client.invoke(self._id, "generateOffer", params)

    async def process_offer(
        self,
        offer: str,
    ) -> str:
        """Processes SDP offer of the remote peer, and generates an SDP answer based on the endpoint's capabilities.

  If no matching capabilities are found, the SDP will contain no codecs.

Throws:

- SDP_PARSE_ERROR If the offer is empty or has errors.
- SDP_END_POINT_ALREADY_NEGOTIATED If the endpoint is already negotiated.
- SDP_END_POINT_PROCESS_OFFER_ERROR if the generated offer is empty. This is most likely due to an internal error.
        """
        params: dict[str, Any] = {}
        params["offer"] = offer
        return await self._client.invoke(self._id, "processOffer", params)

    async def process_answer(
        self,
        answer: str,
    ) -> str:
        """Generates an SDP offer with media capabilities of the Endpoint.
Throws:

- SDP_PARSE_ERROR If the offer is empty or has errors.
- SDP_END_POINT_ALREADY_NEGOTIATED If the endpoint is already negotiated.
- SDP_END_POINT_PROCESS_ANSWER_ERROR if the result of processing the answer is an empty string. This is most likely due to an internal error.
- SDP_END_POINT_NOT_OFFER_GENERATED If the method is invoked before the generateOffer method.
        """
        params: dict[str, Any] = {}
        params["answer"] = answer
        return await self._client.invoke(self._id, "processAnswer", params)

    async def get_local_session_descriptor(
        self,
    ) -> str:
        """Returns the local SDP.

- No offer has been generated: returns null.
- Offer has been generated: returns the SDP offer.
- Offer has been generated and answer processed: returns the agreed SDP.
        """
        return await self._client.invoke(self._id, "getLocalSessionDescriptor", {})

    async def get_remote_session_descriptor(
        self,
    ) -> str:
        """This method returns the remote SDP.
If the negotiation process is not complete, it will return NULL.
        """
        return await self._client.invoke(self._id, "getRemoteSessionDescriptor", {})
