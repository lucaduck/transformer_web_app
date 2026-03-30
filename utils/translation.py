"""
Translation utilities using MarianMT models.
Supports English <-> Spanish translation.
"""

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import logging
from typing import Dict
import time

logger = logging.getLogger(__name__)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def translate_en_to_es(text: str, max_length: int = 512) -> Dict[str, str]:
    """
    Translate English text to Spanish using MarianMT.

    Args:
        text: English text to translate
        max_length: Maximum length of output

    Returns:
        Dict with translated text and metadata
    """
    start_time = time.time()

    try:
        # Load model and tokenizer
        model_name = "Helsinki-NLP/opus-mt-en-es"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(DEVICE)
        model.eval()

        # Truncate if needed
        text = text[:max_length * 4]  # Rough estimate

        # Tokenize
        inputs = tokenizer(text, return_tensors="pt", max_length=512, truncation=True).to(DEVICE)

        # Translate
        with torch.no_grad():
            outputs = model.generate(**inputs, max_length=max_length, num_beams=4)

        translated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

        elapsed = time.time() - start_time

        return {
            "original": text,
            "translated": translated_text,
            "source_lang": "en",
            "target_lang": "es",
            "time_seconds": round(elapsed, 2),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        return {
            "original": text,
            "translated": "",
            "error": str(e),
            "status": "error"
        }


def translate_es_to_en(text: str, max_length: int = 512) -> Dict[str, str]:
    """
    Translate Spanish text to English using MarianMT.

    Args:
        text: Spanish text to translate
        max_length: Maximum length of output

    Returns:
        Dict with translated text and metadata
    """
    start_time = time.time()

    try:
        # Load model and tokenizer
        model_name = "Helsinki-NLP/opus-mt-es-en"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(DEVICE)
        model.eval()

        # Truncate if needed
        text = text[:max_length * 4]

        # Tokenize
        inputs = tokenizer(text, return_tensors="pt", max_length=512, truncation=True).to(DEVICE)

        # Translate
        with torch.no_grad():
            outputs = model.generate(**inputs, max_length=max_length, num_beams=4)

        translated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

        elapsed = time.time() - start_time

        return {
            "original": text,
            "translated": translated_text,
            "source_lang": "es",
            "target_lang": "en",
            "time_seconds": round(elapsed, 2),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        return {
            "original": text,
            "translated": "",
            "error": str(e),
            "status": "error"
        }


def translate(text: str, source_lang: str = "en", target_lang: str = "es") -> Dict:
    """
    Generic translation function.

    Args:
        text: Text to translate
        source_lang: Source language (en, es)
        target_lang: Target language (en, es)

    Returns:
        Translation result dictionary
    """
    if source_lang == "en" and target_lang == "es":
        return translate_en_to_es(text)
    elif source_lang == "es" and target_lang == "en":
        return translate_es_to_en(text)
    else:
        return {
            "status": "error",
            "error": f"Translation pair {source_lang}-{target_lang} not supported. Use en-es or es-en"
        }
