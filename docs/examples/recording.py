"""
Media Recording Example
========================

Receives WebRTC media from a remote peer and records it to a file using
a RecorderEndpoint. Demonstrates the recommended pattern of waiting for
media to flow before starting the recording.

This example shows:
- Creating WebRtcEndpoint and RecorderEndpoint in the same pipeline
- Connecting WebRTC source to the recorder
- Subscribing to MediaFlowInStateChanged to detect media arrival
- Starting recording with record()
- Stopping recording cleanly with stop_and_wait()
- Configuring the recording media profile (WEBM, MP4, etc.)

Usage::

    python recording.py
    python recording.py --output-uri file:///tmp/recording.webm
"""
from __future__ import annotations

import argparse
import asyncio
import logging

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint, RecorderEndpoint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"
DEFAULT_OUTPUT_URI = "file:///tmp/kurento-recording.webm"

# Placeholder SDP offer from a browser.
SAMPLE_SDP_OFFER = (
    "v=0\r\n"
    "o=- 0 0 IN IP4 127.0.0.1\r\n"
    "s=Recording Session\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=audio 1 RTP/SAVPF 111\r\n"
    "a=rtpmap:111 opus/48000/2\r\n"
    "a=sendonly\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendonly\r\n"
)


async def main(kms_url: str, output_uri: str) -> None:
    async with KurentoClient(kms_url) as client:
        # ------------------------------------------------------------------
        # 1. Create the pipeline and media elements.
        # ------------------------------------------------------------------
        pipeline = await MediaPipeline.create(client)

        webrtc_source = await WebRtcEndpoint.create(
            client, media_pipeline=pipeline,
        )

        # RecorderEndpoint stores incoming media at the given URI.
        # media_profile controls the container/codec format:
        #   "WEBM"       -> WebM (VP8 video + Vorbis audio)
        #   "WEBM_VIDEO" -> WebM video-only
        #   "WEBM_AUDIO" -> WebM audio-only
        #   "MP4"        -> MP4 (H.264 video + AAC audio)
        #   "MP4_VIDEO"  -> MP4 video-only
        #   "MP4_AUDIO"  -> MP4 audio-only
        recorder = await RecorderEndpoint.create(
            client,
            media_pipeline=pipeline,
            uri=output_uri,
            media_profile="WEBM",
            stop_on_end_of_stream=True,
        )
        logger.info("Created pipeline, WebRtcEndpoint, and RecorderEndpoint.")
        logger.info("Recording destination: %s", output_uri)

        # ------------------------------------------------------------------
        # 2. Connect the WebRtcEndpoint to the RecorderEndpoint.
        #    Media flows: Browser -> WebRtcEndpoint -> RecorderEndpoint -> File
        # ------------------------------------------------------------------
        await webrtc_source.connect(recorder)
        logger.info("WebRtcEndpoint connected to RecorderEndpoint.")

        # ------------------------------------------------------------------
        # 3. Subscribe to events to know when media starts flowing and
        #    when recording actually starts.
        # ------------------------------------------------------------------
        media_flowing = asyncio.Event()

        async def on_media_flow_in(event: object) -> None:
            """Fired when media starts arriving at the RecorderEndpoint."""
            logger.info("RecorderEndpoint: media is flowing in: %s", event)
            media_flowing.set()

        async def on_recording_started(event: object) -> None:
            """Fired when the RecorderEndpoint actually starts writing."""
            logger.info("Recording has started: %s", event)

        async def on_recording_stopped(event: object) -> None:
            """Fired when the RecorderEndpoint stops writing."""
            logger.info("Recording has stopped: %s", event)

        await recorder.on_media_flow_in_state_changed(on_media_flow_in)
        await recorder.on_recording(on_recording_started)
        await recorder.on_stopped(on_recording_stopped)

        # Also subscribe to errors on the pipeline level.
        async def on_error(event: object) -> None:
            logger.error("Pipeline error: %s", event)

        await pipeline.on_error(on_error)

        # ------------------------------------------------------------------
        # 4. Set up ICE handling for the WebRTC endpoint.
        # ------------------------------------------------------------------
        ice_done = asyncio.Event()

        async def on_ice_candidate_found(event: object) -> None:
            # Send to remote peer via signaling in production.
            logger.info("ICE candidate: %s", event)

        async def on_ice_gathering_done(event: object) -> None:
            logger.info("ICE gathering complete.")
            ice_done.set()

        await webrtc_source.on_ice_candidate_found(on_ice_candidate_found)
        await webrtc_source.on_ice_gathering_done(on_ice_gathering_done)

        # ------------------------------------------------------------------
        # 5. SDP negotiation and ICE gathering.
        # ------------------------------------------------------------------
        sdp_answer = await webrtc_source.process_offer(SAMPLE_SDP_OFFER)
        logger.info("SDP answer generated (%d bytes).", len(sdp_answer))

        await webrtc_source.gather_candidates()

        try:
            await asyncio.wait_for(ice_done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            logger.warning("ICE gathering timed out.")

        # ------------------------------------------------------------------
        # 6. Start recording.
        #    Best practice: wait until media is actually flowing before
        #    calling record(). Otherwise the recorder may create an empty
        #    file while waiting for media.
        # ------------------------------------------------------------------
        logger.info("Waiting for media to arrive at RecorderEndpoint...")
        try:
            await asyncio.wait_for(media_flowing.wait(), timeout=15.0)
        except asyncio.TimeoutError:
            logger.warning("No media arrived within 15s. Starting recording anyway.")

        await recorder.record()
        logger.info("Recording started. Recording for 10 seconds...")

        # ------------------------------------------------------------------
        # 7. Let the recording run for some time.
        # ------------------------------------------------------------------
        await asyncio.sleep(10)

        # ------------------------------------------------------------------
        # 8. Stop recording cleanly.
        #    stop_and_wait() blocks until all buffered data is flushed to
        #    the output file. This ensures no data is lost.
        # ------------------------------------------------------------------
        logger.info("Stopping recording...")
        await recorder.stop_and_wait()
        logger.info("Recording stopped. File saved to: %s", output_uri)

        # ------------------------------------------------------------------
        # 9. Release the pipeline and all elements.
        # ------------------------------------------------------------------
        await pipeline.release()
        logger.info("Pipeline released.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Media recording example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    parser.add_argument(
        "--output-uri",
        default=DEFAULT_OUTPUT_URI,
        help="Recording output URI (default: %(default)s)",
    )
    args = parser.parse_args()
    asyncio.run(main(args.kms_url, args.output_uri))
