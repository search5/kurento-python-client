"""
GStreamer Filter Example
=========================

Inserts a GStreamer video effect between a WebRTC source endpoint and a
WebRTC sink endpoint. The filter modifies the video in real-time before
it reaches the viewer.

This example shows:
- Creating a GStreamerFilter with a GStreamer element command
- Inserting the filter in the media pipeline between two endpoints
- Changing filter properties at runtime with set_element_property()
- Chaining multiple filters in sequence

Common GStreamer filter commands:
- ``clockoverlay``       -- overlay a clock on the video
- ``textoverlay``        -- overlay static text on the video
- ``timeoverlay``        -- overlay timestamps on the video
- ``videoflip method=2`` -- flip video horizontally
- ``coloreffects preset=sepia`` -- apply sepia color effect
- ``edgetv``             -- edge detection effect
- ``agingtv``            -- film aging effect
- ``vertigotv``          -- vertigo zoom-rotation effect

Note: Some elements require additional GStreamer packages to be installed
on the KMS host (e.g., ``gstreamer1.0-plugins-good``, ``gstreamer1.0-x``).

Usage::

    python filter.py
    python filter.py --filter-command "videoflip method=2"
"""
from __future__ import annotations

import argparse
import asyncio
import logging

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint
from kurento.filters import GStreamerFilter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"
DEFAULT_FILTER_COMMAND = "clockoverlay"

# Placeholder SDP offer from a browser.
SAMPLE_SDP_OFFER = (
    "v=0\r\n"
    "o=- 0 0 IN IP4 127.0.0.1\r\n"
    "s=Filter Session\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendrecv\r\n"
)


async def main(kms_url: str, filter_command: str) -> None:
    async with KurentoClient(kms_url) as client:
        # ------------------------------------------------------------------
        # 1. Create the pipeline and elements.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)

        # The WebRTC endpoint that communicates with the browser.
        # The browser sends video, which passes through the filter, and
        # receives the filtered video back.
        webrtc = await WebRtcEndpoint.create(client, media_pipeline=pipeline)

        # Create a GStreamerFilter with the specified command.
        # Each GStreamerFilter wraps exactly one GStreamer element.
        gst_filter = await GStreamerFilter.create(
            client,
            media_pipeline=pipeline,
            command=filter_command,
        )
        logger.info("Created pipeline, WebRtcEndpoint, and GStreamerFilter.")
        logger.info("Filter command: %s", filter_command)

        # ------------------------------------------------------------------
        # 2. Build the media pipeline graph.
        #
        #    Browser -> WebRtcEndpoint -> GStreamerFilter -> WebRtcEndpoint -> Browser
        #
        #    The WebRTC endpoint's source feeds into the filter's sink.
        #    The filter's source feeds back into the WebRTC endpoint's sink.
        #    This creates a loopback with a video effect applied.
        # ------------------------------------------------------------------
        await webrtc.connect(gst_filter)
        await gst_filter.connect(webrtc)
        logger.info("Media pipeline: WebRtcEndpoint -> GStreamerFilter -> WebRtcEndpoint")

        # ------------------------------------------------------------------
        # 3. (Optional) Modify filter properties at runtime.
        #    For example, if using 'textoverlay', you could change the text.
        # ------------------------------------------------------------------
        if filter_command.startswith("textoverlay"):
            await gst_filter.set_element_property("text", "Hello from Kurento!")
            await gst_filter.set_element_property("font-desc", "Sans 24")
            logger.info("Set textoverlay properties.")
        elif filter_command.startswith("clockoverlay"):
            await gst_filter.set_element_property("font-desc", "Sans Bold 18")
            logger.info("Set clockoverlay font.")

        # ------------------------------------------------------------------
        # 4. ICE and SDP negotiation.
        # ------------------------------------------------------------------
        ice_done = asyncio.Event()

        async def on_ice_candidate_found(event: object) -> None:
            logger.info("ICE candidate: %s", event)

        async def on_ice_gathering_done(event: object) -> None:
            logger.info("ICE gathering complete.")
            ice_done.set()

        await webrtc.on_ice_candidate_found(on_ice_candidate_found)
        await webrtc.on_ice_gathering_done(on_ice_gathering_done)

        sdp_answer = await webrtc.process_offer(SAMPLE_SDP_OFFER)
        logger.info("SDP answer generated (%d bytes).", len(sdp_answer))

        await webrtc.gather_candidates()

        try:
            await asyncio.wait_for(ice_done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            logger.warning("ICE gathering timed out.")

        # ------------------------------------------------------------------
        # 5. The filtered loopback session is now active.
        # ------------------------------------------------------------------
        logger.info("Filter session active. Running for 15 seconds...")
        await asyncio.sleep(15)

        # ------------------------------------------------------------------
        # 6. Demonstrate hot-swapping: disconnect the filter and create a
        #    new one with a different effect.
        # ------------------------------------------------------------------
        logger.info("Hot-swapping filter to 'edgetv'...")

        # Disconnect existing connections.
        await webrtc.disconnect(gst_filter)
        await gst_filter.disconnect(webrtc)

        # Create a new filter with a different effect.
        edge_filter = await GStreamerFilter.create(
            client,
            media_pipeline=pipeline,
            command="edgetv",
        )

        # Reconnect through the new filter.
        await webrtc.connect(edge_filter)
        await edge_filter.connect(webrtc)
        logger.info("New pipeline: WebRtcEndpoint -> edgetv -> WebRtcEndpoint")

        # Let the new effect run for a while.
        await asyncio.sleep(10)

        # ------------------------------------------------------------------
        # 7. Release the pipeline and all elements.
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Pipeline released. Filter session ended.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GStreamer filter example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    parser.add_argument(
        "--filter-command",
        default=DEFAULT_FILTER_COMMAND,
        help="GStreamer element command (default: %(default)s)",
    )
    args = parser.parse_args()
    asyncio.run(main(args.kms_url, args.filter_command))
