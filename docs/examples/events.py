"""
Event Handling Example
=======================

Demonstrates subscribing to and handling various Kurento events. Events are
the primary mechanism for receiving asynchronous notifications from the media
server about state changes, errors, ICE candidates, and media flow.

This example shows:
- Subscribing to events using on_<event_name>() convenience methods
- Handling ICE candidate discovery events (IceCandidateFound)
- Handling ICE state transitions (IceComponentStateChanged)
- Detecting media flow changes (MediaFlowInStateChanged, MediaFlowOutStateChanged)
- Monitoring connection state (ConnectionStateChanged, MediaStateChanged)
- Catching errors at the pipeline level (Error event)
- Unsubscribing from events when no longer needed
- Using both sync and async event handlers

Usage::

    python events.py
"""
from __future__ import annotations

import argparse
import asyncio
import logging
from datetime import datetime, timezone

from kurento.client import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KMS_URL = "ws://localhost:8888/kurento"

# Placeholder SDP offer.
SAMPLE_SDP_OFFER = (
    "v=0\r\n"
    "o=- 0 0 IN IP4 127.0.0.1\r\n"
    "s=Event Demo\r\n"
    "c=IN IP4 0.0.0.0\r\n"
    "t=0 0\r\n"
    "m=audio 1 RTP/SAVPF 111\r\n"
    "a=rtpmap:111 opus/48000/2\r\n"
    "a=sendrecv\r\n"
    "m=video 1 RTP/SAVPF 96\r\n"
    "a=rtpmap:96 VP8/90000\r\n"
    "a=sendrecv\r\n"
)


# ======================================================================
# Event handler functions
# ======================================================================

# Event handlers can be regular functions (synchronous) ...
def handle_error_sync(event: object) -> None:
    """Synchronous error handler.

    The client will call this directly on the event loop thread.
    Keep it fast -- do not perform blocking I/O here.
    """
    logger.error("[SYNC] Pipeline error: %s", event)


# ... or async coroutines (asynchronous).
async def handle_error_async(event: object) -> None:
    """Asynchronous error handler.

    The client schedules this as an asyncio task, so you can safely
    perform async I/O (e.g., logging to a remote service, sending
    notifications, writing to a database).
    """
    logger.error("[ASYNC] Pipeline error: %s", event)
    # Example: you could notify an external service here.
    # await notify_admin(event)


async def main(kms_url: str) -> None:
    async with KurentoClient(kms_url) as client:
        pipeline = await MediaPipeline.create(client)
        webrtc = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        logger.info("Pipeline and WebRtcEndpoint created.")

        # ==================================================================
        # 1. Error events (on the pipeline -- catches errors from ALL
        #    elements in the pipeline).
        # ==================================================================
        error_sub_id = await pipeline.on_error(handle_error_sync)
        logger.info("Subscribed to pipeline Error events (sub_id=%s).", error_sub_id)

        # ==================================================================
        # 2. ICE candidate events.
        #    IceCandidateFound fires each time a new local ICE candidate
        #    is discovered during the gathering process. You MUST subscribe
        #    to this event BEFORE calling gather_candidates().
        # ==================================================================
        ice_candidates_found: list[object] = []

        async def on_ice_candidate_found(event: object) -> None:
            ice_candidates_found.append(event)
            logger.info(
                "[ICE] Candidate #%d found: %s",
                len(ice_candidates_found),
                event,
            )

        ice_candidate_sub = await webrtc.on_ice_candidate_found(on_ice_candidate_found)
        logger.info("Subscribed to IceCandidateFound (sub_id=%s).", ice_candidate_sub)

        # ==================================================================
        # 3. ICE gathering done event.
        #    Fires once when all ICE candidates have been discovered.
        # ==================================================================
        gathering_done = asyncio.Event()

        async def on_ice_gathering_done(event: object) -> None:
            logger.info(
                "[ICE] Gathering complete. Total candidates found: %d",
                len(ice_candidates_found),
            )
            gathering_done.set()

        ice_done_sub = await webrtc.on_ice_gathering_done(on_ice_gathering_done)

        # ==================================================================
        # 4. ICE component state changes.
        #    Tracks the ICE connection lifecycle:
        #    DISCONNECTED -> GATHERING -> CONNECTING -> CONNECTED -> READY
        #    (or FAILED if connectivity checks fail)
        # ==================================================================
        async def on_ice_component_state_changed(event: object) -> None:
            timestamp = datetime.now(timezone.utc).isoformat()
            logger.info("[ICE] Component state changed at %s: %s", timestamp, event)

        await webrtc.on_ice_component_state_changed(on_ice_component_state_changed)

        # ==================================================================
        # 5. Connection state changes (RTP level).
        #    CONNECTED: At least one RTP/RTCP flow exists.
        #    DISCONNECTED: No RTCP packets for ~5 seconds.
        # ==================================================================
        async def on_connection_state_changed(event: object) -> None:
            logger.info("[RTP] Connection state changed: %s", event)

        await webrtc.on_connection_state_changed(on_connection_state_changed)

        # ==================================================================
        # 6. Media state changes (RTP session level).
        #    Similar to connection state, but reflects the overall RTP
        #    session health rather than individual connections.
        # ==================================================================
        async def on_media_state_changed(event: object) -> None:
            logger.info("[RTP] Media state changed: %s", event)

        await webrtc.on_media_state_changed(on_media_state_changed)

        # ==================================================================
        # 7. Media flow events.
        #    MediaFlowInStateChanged: fired when media starts or stops
        #    arriving at this element's sink pad.
        #    MediaFlowOutStateChanged: fired when media starts or stops
        #    leaving this element's source pad.
        #
        #    These are more immediate than ConnectionStateChanged and are
        #    useful for detecting short-term interruptions.
        # ==================================================================
        async def on_media_flow_in(event: object) -> None:
            logger.info("[FLOW] Media flow IN state changed: %s", event)

        async def on_media_flow_out(event: object) -> None:
            logger.info("[FLOW] Media flow OUT state changed: %s", event)

        flow_in_sub = await webrtc.on_media_flow_in_state_changed(on_media_flow_in)
        flow_out_sub = await webrtc.on_media_flow_out_state_changed(on_media_flow_out)

        # ==================================================================
        # 8. Element connection/disconnection events.
        #    Fired when this element is connected to or disconnected from
        #    another element in the pipeline.
        # ==================================================================
        async def on_element_connected(event: object) -> None:
            logger.info("[TOPOLOGY] Element connected: %s", event)

        async def on_element_disconnected(event: object) -> None:
            logger.info("[TOPOLOGY] Element disconnected: %s", event)

        await webrtc.on_element_connected(on_element_connected)
        await webrtc.on_element_disconnected(on_element_disconnected)

        # ==================================================================
        # 9. New candidate pair selected.
        #    Fires when the ICE agent selects a new candidate pair for
        #    media transport. This can happen during the session if a
        #    better pair is discovered.
        # ==================================================================
        async def on_new_candidate_pair(event: object) -> None:
            logger.info("[ICE] New candidate pair selected: %s", event)

        await webrtc.on_new_candidate_pair_selected(on_new_candidate_pair)

        # ==================================================================
        # Now trigger the WebRTC session to generate events.
        # ==================================================================

        # Connect endpoint to itself (loopback) to trigger topology events.
        await webrtc.connect(webrtc)
        logger.info("Loopback connection established.")

        # SDP negotiation.
        sdp_answer = await webrtc.process_offer(SAMPLE_SDP_OFFER)
        logger.info("SDP answer generated (%d bytes).", len(sdp_answer))

        # Start ICE gathering to trigger ICE events.
        await webrtc.gather_candidates()
        logger.info("ICE gathering started. Waiting for events...")

        # Wait for ICE gathering to complete.
        try:
            await asyncio.wait_for(gathering_done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            logger.warning("ICE gathering timed out after 30 seconds.")

        # Let the session run to observe media flow events.
        logger.info("Session active. Observing events for 10 seconds...")
        await asyncio.sleep(10)

        # ==================================================================
        # 10. Unsubscribe from specific events.
        #     You can selectively stop receiving certain events while
        #     keeping other subscriptions active.
        # ==================================================================
        logger.info("Unsubscribing from MediaFlowIn and MediaFlowOut events...")
        await webrtc.unsubscribe(flow_in_sub)
        await webrtc.unsubscribe(flow_out_sub)
        logger.info("Unsubscribed. These events will no longer fire.")

        # Let it run a bit more to show that unsubscribed events are silent.
        await asyncio.sleep(3)

        # ==================================================================
        # 11. Summary and cleanup.
        # ==================================================================
        logger.info(
            "Event demo complete. Total ICE candidates discovered: %d",
            len(ice_candidates_found),
        )

        await pipeline.release()
        logger.info("Pipeline released.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Event handling example")
    parser.add_argument("--kms-url", default=KMS_URL, help="KMS WebSocket URL")
    args = parser.parse_args()
    asyncio.run(main(args.kms_url))
