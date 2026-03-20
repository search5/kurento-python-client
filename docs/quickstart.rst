Quick Start
===========

Installation
------------

.. code-block:: bash

   pip install kurento-client

Basic Usage
-----------

.. code-block:: python

   import asyncio
   from kurento import KurentoClient
   from kurento.core import MediaPipeline
   from kurento.elements import WebRtcEndpoint

   async def main():
       async with KurentoClient("ws://localhost:8888/kurento") as client:
           # Create a pipeline
           pipeline = await MediaPipeline.create(client)

           # Create endpoints
           webrtc = await WebRtcEndpoint.create(client, media_pipeline=pipeline)

           # Get SDP offer
           offer = await webrtc.generate_offer()
           print(f"SDP Offer: {offer[:50]}...")

           # Release resources
           await pipeline.release()

   asyncio.run(main())

Event Handling
--------------

.. code-block:: python

   async def on_ice_candidate(event):
       print(f"ICE candidate: {event}")

   # Subscribe to events
   sub_id = await webrtc.on_ice_candidate_found(on_ice_candidate)

   # Unsubscribe
   await webrtc.unsubscribe(sub_id)
