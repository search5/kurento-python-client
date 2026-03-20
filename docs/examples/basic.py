"""
Basic Kurento Client Example
=============================

Demonstrates the fundamental workflow of connecting to Kurento Media Server,
creating a MediaPipeline, creating a WebRtcEndpoint inside that pipeline,
generating an SDP offer, and properly releasing all resources.

This example shows:
- Connecting to KMS using the async context manager pattern
- Creating a MediaPipeline (the top-level container for media elements)
- Creating a WebRtcEndpoint inside the pipeline
- Generating an SDP offer from the server side
- Querying object metadata (name, creation time, children)
- Releasing resources explicitly and via context manager

Usage::

    python basic.py
    python basic.py --kms-url ws://192.168.1.100:8888/kurento
"""
from __future__ import annotations

import argparse
import asyncio
import logging

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint

# Enable logging to see JSON-RPC traffic (optional)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"


async def main(kms_url: str) -> None:
    # ------------------------------------------------------------------
    # 1. Connect to Kurento Media Server using the async context manager.
    #    This ensures the WebSocket connection is properly closed on exit,
    #    even if an exception occurs.
    # ------------------------------------------------------------------
    async with KurentoClient(kms_url) as client:
        logger.info("Connected to KMS at %s", kms_url)

        # ------------------------------------------------------------------
        # 2. Create a MediaPipeline.
        #    A pipeline is the top-level container for all media elements.
        #    Every media element must belong to exactly one pipeline.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)
        logger.info("Created pipeline: %s", pipeline._id)

        # ------------------------------------------------------------------
        # 3. Create a WebRtcEndpoint inside the pipeline.
        #    This endpoint handles WebRTC communication (SDP negotiation,
        #    ICE candidate exchange, and media streaming).
        # ------------------------------------------------------------------
        webrtc = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        logger.info("Created WebRtcEndpoint: %s", webrtc._id)

        # ------------------------------------------------------------------
        # 4. Query some properties of the created objects.
        # ------------------------------------------------------------------
        pipeline_name = await pipeline.get_name()
        logger.info("Pipeline name: %s", pipeline_name)

        creation_time = await webrtc.get_creation_time()
        logger.info("WebRtcEndpoint creation time: %d", creation_time)

        children = await pipeline.get_children()
        logger.info("Pipeline has %d child element(s)", len(children))

        # ------------------------------------------------------------------
        # 5. Generate an SDP offer from the server side.
        #    In a real application, you would send this offer to a remote
        #    WebRTC peer (e.g., a browser) via your signaling channel, and
        #    then process the answer from the peer.
        # ------------------------------------------------------------------
        sdp_offer = await webrtc.generate_offer()
        logger.info("Generated SDP offer (%d bytes):\n%s", len(sdp_offer), sdp_offer[:200])

        # ------------------------------------------------------------------
        # 6. Optionally, set a friendly name and add metadata tags.
        # ------------------------------------------------------------------
        await webrtc.set_name("my-webrtc-endpoint")
        await webrtc.add_tag("purpose", "basic-example")
        tag_value = await webrtc.get_tag("purpose")
        logger.info("Tag 'purpose' = %s", tag_value)

        # ------------------------------------------------------------------
        # 7. Release the pipeline. This also releases all child elements
        #    (the WebRtcEndpoint in this case).
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Pipeline released. All child elements freed.")

    # The KurentoClient context manager closes the WebSocket connection here.
    logger.info("Disconnected from KMS.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Basic Kurento client example")
    parser.add_argument(
        "--kms-url",
        default=KMS_URL,
        help="Kurento Media Server WebSocket URL (default: %(default)s)",
    )
    args = parser.parse_args()
    asyncio.run(main(args.kms_url))
