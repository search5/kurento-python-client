Examples
========

Complete, runnable examples demonstrating common use cases of the Kurento
Python client. Each script can be executed directly and connects to a
Kurento Media Server at ``ws://localhost:8888/kurento`` by default (override
with the ``--kms-url`` argument).

Prerequisites
-------------

- A running Kurento Media Server (7.x)
- The ``kurento-client`` Python package installed::

    pip install kurento-client

.. contents:: Example list
   :local:
   :depth: 1


basic.py -- Connect and Create
-------------------------------

The minimal Kurento workflow: connect to KMS, create a pipeline and a
WebRtcEndpoint, generate an SDP offer, query metadata, and release
resources.  Illustrates the ``async with KurentoClient(...)`` context
manager pattern.

.. literalinclude:: basic.py
   :language: python


loopback.py -- WebRTC Loopback
-------------------------------

Creates a single WebRtcEndpoint and connects it to itself so that any
media sent by the remote peer is echoed back.  Covers SDP offer/answer
processing, Trickle ICE candidate handling, and ICE gathering completion.

.. literalinclude:: loopback.py
   :language: python


one_to_one.py -- 1:1 Video Call
--------------------------------

Two WebRtcEndpoints in the same pipeline, connected bidirectionally.
Shows how to build a basic two-party video call with independent SDP
negotiation and ICE handling for each participant, plus bandwidth
configuration.

.. literalinclude:: one_to_one.py
   :language: python


recording.py -- Media Recording
--------------------------------

Receives WebRTC media and records it to a file using RecorderEndpoint.
Demonstrates the recommended pattern: subscribe to ``MediaFlowInStateChanged``
to detect media arrival, call ``record()`` only when media is flowing,
and use ``stop_and_wait()`` for a clean shutdown.

.. literalinclude:: recording.py
   :language: python


player.py -- Media Playback
-----------------------------

Plays a file or URL through PlayerEndpoint and delivers it to a browser
via WebRtcEndpoint.  Shows ``play()``, ``EndOfStream`` detection, seeking,
and video info queries.

.. literalinclude:: player.py
   :language: python


filter.py -- GStreamer Video Filter
------------------------------------

Inserts a GStreamerFilter between a WebRTC source and sink to apply a
real-time video effect (e.g., ``clockoverlay``, ``edgetv``).  Also
demonstrates hot-swapping the filter at runtime and modifying element
properties with ``set_element_property()``.

.. literalinclude:: filter.py
   :language: python


events.py -- Event Handling
----------------------------

A comprehensive tour of Kurento's event system.  Subscribes to ICE
candidate events, ICE state transitions, RTP connection and media state
changes, media flow events, element topology changes, and pipeline-level
errors.  Shows both synchronous and asynchronous handler functions, and
how to unsubscribe from events.

.. literalinclude:: events.py
   :language: python
