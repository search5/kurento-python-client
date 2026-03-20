"""
WebRTC Loopback Example
========================

Creates a single WebRtcEndpoint and connects it to itself, so that any media
sent by the remote peer is looped back to the same peer. This is the simplest
possible WebRTC media scenario and is useful for testing connectivity.

This example shows:
- Creating a pipeline and WebRtcEndpoint
- Processing an SDP offer from a remote peer (browser)
- Subscribing to ICE candidate events (Trickle ICE)
- Gathering ICE candidates
- Connecting an endpoint to itself (loopback)
- Waiting for ICE gathering to complete

In a real application, the SDP offer comes from a browser's RTCPeerConnection
and ICE candidates are exchanged over a signaling channel (e.g., WebSocket).

Usage::

    python loopback.py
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

# Placeholder SDP offer simulating what a browser would send.
# In production, this comes from the browser's RTCPeerConnection.createOffer().
SAMPLE_SDP_OFFER = (
    "v=0\r\n"
    "o=- 0 0 IN IP4 127.0.0.1\r\n"
    "s=Kurento Loopback\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendrecv\r\n"
)


async def main(kms_url: str) -> None:
    async with KurentoClient(kms_url) as client:
        # ------------------------------------------------------------------
        # 1. Create a MediaPipeline and a WebRtcEndpoint.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)
        webrtc = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        logger.info("Pipeline and WebRtcEndpoint created.")

        # ------------------------------------------------------------------
        # 2. Connect the endpoint to itself for loopback.
        #    Media flowing out of the endpoint's source pad is fed back
        #    into its own sink pad. This means the remote peer will see
        #    (and hear) their own video and audio.
        # ------------------------------------------------------------------
        await webrtc.connect(webrtc)
        logger.info("WebRtcEndpoint connected to itself (loopback).")

        # ------------------------------------------------------------------
        # 3. Subscribe to ICE events BEFORE gathering candidates.
        #    This is critical: if you gather first, you may miss candidates.
        # ------------------------------------------------------------------
        # Use an asyncio.Event to know when gathering is done.
        gathering_done = asyncio.Event()

        async def on_ice_candidate_found(event: object) -> None:
            """Called each time a new local ICE candidate is discovered.

            In a real application, you would send this candidate to the
            remote peer via your signaling channel so the remote peer
            can add it with RTCPeerConnection.addIceCandidate().
            """
            logger.info("ICE candidate found: %s", event)

        async def on_ice_gathering_done(event: object) -> None:
            """Called when all ICE candidates have been gathered."""
            logger.info("ICE gathering complete.")
            gathering_done.set()

        await webrtc.on_ice_candidate_found(on_ice_candidate_found)
        await webrtc.on_ice_gathering_done(on_ice_gathering_done)
        logger.info("ICE event listeners registered.")

        # ------------------------------------------------------------------
        # 4. Process the SDP offer from the remote peer.
        #    The server generates an SDP answer that must be sent back to
        #    the remote peer via the signaling channel.
        # ------------------------------------------------------------------
        sdp_answer = await webrtc.process_offer(SAMPLE_SDP_OFFER)
        logger.info("SDP answer generated (%d bytes):\n%s", len(sdp_answer), sdp_answer[:300])

        # ------------------------------------------------------------------
        # 5. Start gathering ICE candidates.
        #    This triggers asynchronous discovery. Each candidate will be
        #    reported through the IceCandidateFound event registered above.
        # ------------------------------------------------------------------
        await webrtc.gather_candidates()
        logger.info("ICE gathering started. Waiting for completion...")

        # Wait for all candidates to be gathered (with a timeout).
        try:
            await asyncio.wait_for(gathering_done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            logger.warning("ICE gathering did not complete within 30 seconds.")

        # ------------------------------------------------------------------
        # 6. At this point, in a real app, the WebRTC session would be
        #    active and media would flow in a loop. We keep the session
        #    alive for a short time to demonstrate, then clean up.
        # ------------------------------------------------------------------
        logger.info("Loopback session is active. Press Ctrl+C or wait 5s...")
        await asyncio.sleep(5)

        # ------------------------------------------------------------------
        # 7. Release the pipeline (and all its children).
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Pipeline released. Session ended.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WebRTC loopback example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    args = parser.parse_args()
    asyncio.run(main(args.kms_url))
