# AUTO-GENERATED from elements.kmd.json — do not edit manually
# Version: 7.3.1-dev
from __future__ import annotations

from enum import Enum


class MediaProfileSpecType(Enum):
    """Media profile, used by the RecorderEndpoint builder to specify the codecs and media container that should be used for the recordings."""
    WEBM = "WEBM"
    MKV = "MKV"
    MP4 = "MP4"
    WEBM_VIDEO_ONLY = "WEBM_VIDEO_ONLY"
    WEBM_AUDIO_ONLY = "WEBM_AUDIO_ONLY"
    MKV_VIDEO_ONLY = "MKV_VIDEO_ONLY"
    MKV_AUDIO_ONLY = "MKV_AUDIO_ONLY"
    MP4_VIDEO_ONLY = "MP4_VIDEO_ONLY"
    MP4_AUDIO_ONLY = "MP4_AUDIO_ONLY"
    JPEG_VIDEO_ONLY = "JPEG_VIDEO_ONLY"
    KURENTO_SPLIT_RECORDER = "KURENTO_SPLIT_RECORDER"
    FLV = "FLV"
