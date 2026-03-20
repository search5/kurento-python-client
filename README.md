# kurento-python-client

Python client library for [Kurento Media Server](https://kurento.openvidu.io/) 7.x.

Auto-generated from `.kmd.json` specs using XSLT 3.0 + Python preprocessing.

## Installation

```bash
pip install .
```

## Quick Start

```python
import asyncio
from kurento import KurentoClient
from kurento.core import MediaPipeline
from kurento.elements import WebRtcEndpoint

async def main():
    async with KurentoClient("ws://localhost:8888/kurento") as client:
        pipeline = await MediaPipeline.create(client)
        endpoint = await WebRtcEndpoint.create(client, media_pipeline=pipeline)
        offer = await endpoint.generate_offer()
        print(f"SDP Offer: {offer[:50]}...")
        await pipeline.release()

asyncio.run(main())
```

## Code Generation

```bash
pip install saxonche
python tools/generate.py              # all modules
python tools/generate.py core         # core only
python tools/generate.py --lang=ko    # Korean docs
```

## Testing

```bash
pip install pytest pytest-asyncio
pytest tests/
```

## Documentation

```bash
pip install sphinx sphinx-rtd-theme sphinx-intl
cd docs && make html
# English: docs/_build/en/index.html
# Korean:  docs/_build/ko/index.html
```

## Examples

```bash
python docs/examples/basic.py
python docs/examples/loopback.py
python docs/examples/recording.py
python docs/examples/player.py
python docs/examples/filter.py
python docs/examples/events.py
python docs/examples/one_to_one.py
```

## License

BSD 3-Clause License. See [LICENSE](LICENSE).
