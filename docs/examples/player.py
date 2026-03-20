"""
Media Player Example
=====================

Plays a media file (or URL) using a PlayerEndpoint and sends it to a remote
WebRTC peer via a WebRtcEndpoint. This is the standard pattern for
server-side media playback to a browser.

This example shows:
- Creating a PlayerEndpoint with a source URI
- Connecting the player to a WebRtcEndpoint for delivery
- Starting playback with play()
- Subscribing to EndOfStream to detect when the file finishes
- Seeking to a specific position in a seekable file
- Querying video information (resolution, duration, etc.)

Supported source URI formats:
- ``file:///path/to/video.mp4`` (local file on the KMS host)
- ``http(s)://host/path/to/video.mp4`` (HTTP/HTTPS)
- ``rtsp://host/stream`` (RTSP from an IP camera)

Usage::

    python player.py
    python player.py --source-uri file:///opt/media/sample.mp4
"""
from __future__ import annotations

import argparse
import asyncio
import logging

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import PlayerEndpoint, WebRtcEndpoint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"
DEFAULT_SOURCE_URI = "file:///opt/media/sample.webm"

# Placeholder SDP offer from a browser that wants to receive media.
VIEWER_SDP_OFFER = (
    "v=0\r\n"
    "o=- 0 0 IN IP4 127.0.0.1\r\n"
    "s=Player Viewer\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=audio 1 RTP/SAVPF 111\r\n"
    "a=rtpmap:111 opus/48000/2\r\n"
    "a=recvonly\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=recvonly\r\n"
)


async def main(kms_url: str, source_uri: str) -> None:
    async with KurentoClient(kms_url) as client:
        # ------------------------------------------------------------------
        # 1. Create the pipeline and media elements.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)

        # PlayerEndpoint reads from the source URI.
        # network_cache: buffer size in ms for network sources (default 2000).
        player = await PlayerEndpoint.create(
            client,
            media_pipeline=pipeline,
            uri=source_uri,
            network_cache=2000,
        )

        # WebRtcEndpoint delivers media to the remote browser peer.
        webrtc_viewer = await WebRtcEndpoint.create(
            client, media_pipeline=pipeline,
        )
        logger.info("Created pipeline, PlayerEndpoint, and WebRtcEndpoint.")
        logger.info("Source URI: %s", source_uri)

        # ------------------------------------------------------------------
        # 2. Connect the player to the WebRTC endpoint.
        #    Media flows: File -> PlayerEndpoint -> WebRtcEndpoint -> Browser
        # ------------------------------------------------------------------
        await player.connect(webrtc_viewer)
        logger.info("PlayerEndpoint connected to WebRtcEndpoint.")

        # ------------------------------------------------------------------
        # 3. Subscribe to player events.
        # ------------------------------------------------------------------
        playback_finished = asyncio.Event()

        async def on_end_of_stream(event: object) -> None:
            """Fired when the player reaches the end of the media file."""
            logger.info("End of stream reached.")
            playback_finished.set()

        async def on_error(event: object) -> None:
            """Fired on any error (e.g., file not found, permission denied)."""
            logger.error("Error event: %s", event)
            playback_finished.set()

        await player.on_end_of_stream(on_end_of_stream)
        await pipeline.on_error(on_error)

        # ------------------------------------------------------------------
        # 4. Set up ICE for the WebRTC endpoint.
        # ------------------------------------------------------------------
        ice_done = asyncio.Event()

        async def on_ice_candidate_found(event: object) -> None:
            # In production, send to the viewer's browser via signaling.
            logger.info("ICE candidate: %s", event)

        async def on_ice_gathering_done(event: object) -> None:
            logger.info("ICE gathering complete.")
            ice_done.set()

        await webrtc_viewer.on_ice_candidate_found(on_ice_candidate_found)
        await webrtc_viewer.on_ice_gathering_done(on_ice_gathering_done)

        # ------------------------------------------------------------------
        # 5. SDP negotiation with the viewer.
        # ------------------------------------------------------------------
        sdp_answer = await webrtc_viewer.process_offer(VIEWER_SDP_OFFER)
        logger.info("SDP answer for viewer (%d bytes).", len(sdp_answer))

        await webrtc_viewer.gather_candidates()

        try:
            await asyncio.wait_for(ice_done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            logger.warning("ICE gathering timed out.")

        # ------------------------------------------------------------------
        # 6. Start playback.
        # ------------------------------------------------------------------
        await player.play()
        logger.info("Playback started.")

        # ------------------------------------------------------------------
        # 7. (Optional) Query video information and demonstrate seeking.
        # ------------------------------------------------------------------
        try:
            video_info = await player.get_video_info()
            logger.info("Video info: %s", video_info)
        except Exception as exc:
            logger.debug("Could not get video info: %s", exc)

        # Seek to 5 seconds into the file (if seekable).
        try:
            await player.set_position(5000)  # position in milliseconds
            logger.info("Seeked to 5000 ms.")
        except Exception as exc:
            logger.debug("Seeking not supported or failed: %s", exc)

        # ------------------------------------------------------------------
        # 8. Wait for end of stream or a maximum timeout.
        # ------------------------------------------------------------------
        logger.info("Waiting for playback to finish (max 60s)...")
        try:
            await asyncio.wait_for(playback_finished.wait(), timeout=60.0)
        except asyncio.TimeoutError:
            logger.info("Playback timeout reached (60s). Stopping.")

        # ------------------------------------------------------------------
        # 9. Release all resources.
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Pipeline released. Playback session ended.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Media player example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    parser.add_argument(
        "--source-uri",
        default=DEFAULT_SOURCE_URI,
        help="Media source URI (default: %(default)s)",
    )
    args = parser.parse_args()
    asyncio.run(main(args.kms_url, args.source_uri))
