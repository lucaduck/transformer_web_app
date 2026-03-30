"""
Model loader and cache manager for Transformers.
Uses Streamlit's caching for fast model loading.
"""

import torch
import streamlit as st
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    AutoModelForSequenceClassification,
    pipeline,
)
from typing import Tuple, Dict
import logging

logger = logging.getLogger(__name__)

# Determine device
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


@st.cache_resource
def load_translation_model(model_name: str = "Helsinki-NLP/opus-mt-en-es") -> Tuple:
    """
    Load MarianMT model for translation (cached).

    Args:
        model_name: HuggingFace model ID

    Returns:
        Tuple of (model, tokenizer)
    """
    logger.info(f"Loading translation model: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(DEVICE)
    model.eval()
    return model, tokenizer


@st.cache_resource
def load_summarization_model(model_name: str = "google-t5/t5-base") -> Tuple:
    """
    Load T5 model for summarization (cached).

    Args:
        model_name: HuggingFace model ID

    Returns:
        Tuple of (model, tokenizer)
    """
    logger.info(f"Loading summarization model: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(DEVICE)
    model.eval()
    return model, tokenizer


@st.cache_resource
def load_translation_pipeline(
    source_lang: str = "en",
    target_lang: str = "es"
) -> Tuple[str, object]:
    """
    Load translation pipeline using HuggingFace pipelines API.

    Args:
        source_lang: Source language code (en, es, etc.)
        target_lang: Target language code

    Returns:
        Tuple of (model_name, pipeline)
    """
    # Map language codes to HuggingFace model names
    model_map = {
        ("en", "es"): "Helsinki-NLP/opus-mt-en-es",
        ("es", "en"): "Helsinki-NLP/opus-mt-es-en",
    }

    model_name = model_map.get((source_lang, target_lang))
    if not model_name:
        raise ValueError(f"Translation pair {source_lang}-{target_lang} not supported")

    logger.info(f"Loading pipeline: {model_name}")
    pipe = pipeline("translation", model=model_name, device=0 if DEVICE == "cuda" else -1)
    return model_name, pipe


@st.cache_resource
def load_summarization_pipeline() -> object:
    """
    Load summarization pipeline (text2text-generation for T5 in transformers 5.x).

    Returns:
        HuggingFace text2text-generation pipeline
    """
    logger.info("Loading summarization pipeline")
    pipe = pipeline(
        "text2text-generation",
        model="google-t5/t5-base",
        device=0 if DEVICE == "cuda" else -1
    )
    return pipe


def get_device_info() -> Dict[str, str]:
    """
    Get device information.

    Returns:
        Dict with device name and model count
    """
    info = {
        "device": DEVICE,
        "cuda_available": str(torch.cuda.is_available()),
    }

    if torch.cuda.is_available():
        info["cuda_device"] = torch.cuda.get_device_name(0)
        info["cuda_memory"] = f"{torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB"

    return info
