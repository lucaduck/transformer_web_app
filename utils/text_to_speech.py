"""
Text-to-Speech utilities using Facebook MMS-TTS models.
Supports English and Spanish text-to-speech conversion.
"""

import torch
import numpy as np
from transformers import pipeline
import logging
import time
import io
import scipy.io.wavfile as wavfile
from typing import Dict

logger = logging.getLogger(__name__)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# Model mapping per language
TTS_MODELS = {
    "en": "facebook/mms-tts-eng",
    "es": "facebook/mms-tts-spa",
}

# Cache for loaded pipelines
_tts_pipelines = {}


def _get_tts_pipeline(lang: str):
    """Get or create a cached TTS pipeline for the given language."""
    if lang not in TTS_MODELS:
        raise ValueError(f"Language '{lang}' not supported. Available: {list(TTS_MODELS.keys())}")

    if lang not in _tts_pipelines:
        model_name = TTS_MODELS[lang]
        logger.info(f"Loading TTS model: {model_name}")
        _tts_pipelines[lang] = pipeline(
            "text-to-speech",
            model=model_name,
            device=0 if DEVICE == "cuda" else -1
        )

    return _tts_pipelines[lang]


def text_to_speech(text: str, lang: str = "en") -> Dict:
    """
    Convert text to speech audio.

    Args:
        text: Text to convert to speech
        lang: Language code ('en' or 'es')

    Returns:
        Dict with audio bytes, sampling rate, and metadata
    """
    start_time = time.time()

    try:
        pipe = _get_tts_pipeline(lang)

        # Generate audio
        result = pipe(text)

        audio_array = np.array(result["audio"])
        sampling_rate = result["sampling_rate"]

        # Convert to WAV bytes for Streamlit playback
        audio_buffer = io.BytesIO()

        # Normalize audio to int16 range
        audio_normalized = np.int16(audio_array / np.max(np.abs(audio_array)) * 32767)
        wavfile.write(audio_buffer, sampling_rate, audio_normalized)
        audio_bytes = audio_buffer.getvalue()

        elapsed = time.time() - start_time

        return {
            "audio_bytes": audio_bytes,
            "sampling_rate": sampling_rate,
            "text": text,
            "text_length": len(text),
            "lang": lang,
            "model": TTS_MODELS[lang],
            "time_seconds": round(elapsed, 2),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"TTS error: {str(e)}")
        return {
            "audio_bytes": None,
            "text": text,
            "error": str(e),
            "status": "error"
        }
