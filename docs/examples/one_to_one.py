"""
One-to-One Video Call Example
==============================

Builds a basic 1:1 video call by creating two WebRtcEndpoints in the same
pipeline and connecting them bidirectionally. Each endpoint represents one
participant in the call.

This example shows:
- Creating two WebRtcEndpoints in a single pipeline
- Bidirectional connection (each endpoint is both source and sink)
- Independent SDP negotiation for each participant
- ICE candidate handling for both endpoints
- Bandwidth configuration (MaxVideoSendBandwidth)

In production, the two participants would be different browser clients
communicating through your signaling server.

Usage::

    python one_to_one.py
"""
from __future__ import annotations

import argparse
import asyncio
import logging

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"

# Placeholder SDP offers simulating two browser peers.
CALLER_SDP_OFFER = (
    "v=0\r\n"
    "o=caller 0 0 IN IP4 127.0.0.1\r\n"
    "s=One-to-One Call\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=audio 1 RTP/SAVPF 111\r\n"
    "a=rtpmap:111 opus/48000/2\r\n"
    "a=sendrecv\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendrecv\r\n"
)

CALLEE_SDP_OFFER = (
    "v=0\r\n"
    "o=callee 0 0 IN IP4 127.0.0.1\r\n"
    "s=One-to-One Call\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=audio 1 RTP/SAVPF 111\r\n"
    "a=rtpmap:111 opus/48000/2\r\n"
    "a=sendrecv\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendrecv\r\n"
)


async def setup_ice_for_endpoint(
    endpoint: WebRtcEndpoint,
    label: str,
) -> asyncio.Event:
    """Register ICE event handlers and start candidate gathering.

    Returns an asyncio.Event that is set when ICE gathering completes.
    """
    gathering_done = asyncio.Event()

    async def on_candidate_found(event: object) -> None:
        # In production: send this candidate to the remote peer via signaling.
        logger.info("[%s] ICE candidate found: %s", label, event)

    async def on_gathering_done(event: object) -> None:
        logger.info("[%s] ICE gathering complete.", label)
        gathering_done.set()

    await endpoint.on_ice_candidate_found(on_candidate_found)
    await endpoint.on_ice_gathering_done(on_gathering_done)

    return gathering_done


async def main(kms_url: str) -> None:
    async with KurentoClient(kms_url) as client:
        # ------------------------------------------------------------------
        # 1. Create a single pipeline for the call.
        #    Both participants share the same pipeline so the media server
        #    can route media between them efficiently.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)
        logger.info("Pipeline created.")

        # ------------------------------------------------------------------
        # 2. Create one WebRtcEndpoint per participant.
        # ------------------------------------------------------------------
        caller_ep = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        callee_ep = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        logger.info("Caller and Callee endpoints created.")

        # ------------------------------------------------------------------
        # 3. (Optional) Configure bandwidth limits.
        #    The default MaxVideoSendBandwidth (500 kbps) is quite low.
        #    For a decent video call, increase it to 2000 kbps (2 Mbps).
        # ------------------------------------------------------------------
        await caller_ep.set_max_video_send_bandwidth(2000)
        await callee_ep.set_max_video_send_bandwidth(2000)
        logger.info("Bandwidth configured: MaxVideoSendBandwidth = 2000 kbps.")

        # ------------------------------------------------------------------
        # 4. Connect endpoints bidirectionally.
        #    caller_ep.connect(callee_ep) sends caller's media TO callee.
        #    callee_ep.connect(caller_ep) sends callee's media TO caller.
        # ------------------------------------------------------------------
        await caller_ep.connect(callee_ep)
        await callee_ep.connect(caller_ep)
        logger.info("Endpoints connected bidirectionally.")

        # ------------------------------------------------------------------
        # 5. Register ICE event handlers for both endpoints.
        # ------------------------------------------------------------------
        caller_ice_done = await setup_ice_for_endpoint(caller_ep, "Caller")
        callee_ice_done = await setup_ice_for_endpoint(callee_ep, "Callee")

        # ------------------------------------------------------------------
        # 6. SDP negotiation for each participant.
        #
        #    In a real application:
        #    - Caller's browser sends an SDP offer to your signaling server.
        #    - Your server calls processOffer() and sends the answer back.
        #    - Same for the Callee.
        # ------------------------------------------------------------------
        caller_sdp_answer = await caller_ep.process_offer(CALLER_SDP_OFFER)
        logger.info("Caller SDP answer generated (%d bytes).", len(caller_sdp_answer))

        callee_sdp_answer = await callee_ep.process_offer(CALLEE_SDP_OFFER)
        logger.info("Callee SDP answer generated (%d bytes).", len(callee_sdp_answer))

        # ------------------------------------------------------------------
        # 7. Start ICE gathering for both endpoints.
        # ------------------------------------------------------------------
        await caller_ep.gather_candidates()
        await callee_ep.gather_candidates()
        logger.info("ICE gathering started for both endpoints.")

        # Wait for both endpoints to finish gathering candidates.
        try:
            await asyncio.wait_for(
                asyncio.gather(caller_ice_done.wait(), callee_ice_done.wait()),
                timeout=30.0,
            )
            logger.info("ICE gathering complete for both endpoints.")
        except asyncio.TimeoutError:
            logger.warning("ICE gathering timed out for one or both endpoints.")

        # ------------------------------------------------------------------
        # 8. The call is now active. In production, the media would flow
        #    between the two browser peers through Kurento.
        # ------------------------------------------------------------------
        logger.info("One-to-one call is active. Keeping alive for 10s...")
        await asyncio.sleep(10)

        # ------------------------------------------------------------------
        # 9. End the call by releasing the pipeline.
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Call ended. Pipeline released.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="One-to-one video call example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    args = parser.parse_args()
    asyncio.run(main(args.kms_url))
