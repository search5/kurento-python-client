# kurento-client-python

Python client library for [Kurento Media Server](https://kurento.openvidu.io/) 7.x.

## Installation

```bash
pip install .
```

## Usage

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
        await pipeline.release()

asyncio.run(main())
```

## Code Generation

```bash
pip install saxonche
python tools/generate.py          # all modules
python tools/generate.py core     # core only
python tools/generate.py --lang=ko  # Korean docs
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
```
