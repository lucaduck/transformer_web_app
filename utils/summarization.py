"""
Summarization utilities using T5 model.
Supports abstractive summarization for English and Spanish text.
"""

import torch
from transformers import pipeline
import logging
from typing import Dict
import time

logger = logging.getLogger(__name__)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def summarize_text(
    text: str,
    max_length: int = 150,
    min_length: int = 50,
    num_beams: int = 4
) -> Dict[str, str]:
    """
    Summarize English or Spanish text using T5-base.

    Args:
        text: Text to summarize
        max_length: Maximum summary length
        min_length: Minimum summary length
        num_beams: Beam search size

    Returns:
        Dict with summarized text and metadata
    """
    start_time = time.time()

    try:
        # Load model (text2text-generation for T5 in transformers 5.x)
        pipe = pipeline(
            "text2text-generation",
            model="google-t5/t5-base",
            device=0 if DEVICE == "cuda" else -1
        )

        # T5 requires "summarize: " prefix
        text_with_prefix = f"summarize: {text}"

        # Truncate if needed (T5 can handle up to 512 tokens)
        # Rough estimate: 1 token ≈ 4 chars
        max_input_length = 512 * 4
        if len(text_with_prefix) > max_input_length:
            text_with_prefix = text_with_prefix[:max_input_length]
            logger.warning("Text truncated to fit model's max length")

        # Summarize
        result = pipe(
            text_with_prefix,
            max_length=max_length,
            min_length=min_length,
            do_sample=False,
            num_beams=num_beams
        )
        summary = result[0]["generated_text"]

        elapsed = time.time() - start_time

        # Calculate compression ratio
        compression_ratio = len(summary) / len(text) if text else 0

        return {
            "original": text,
            "summary": summary,
            "original_length": len(text),
            "summary_length": len(summary),
            "compression_ratio": round(compression_ratio, 2),
            "time_seconds": round(elapsed, 2),
            "model": "google-t5/t5-base",
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Summarization error: {str(e)}")
        return {
            "original": text,
            "summary": "",
            "error": str(e),
            "status": "error"
        }


def summarize_long_text(
    text: str,
    max_length: int = 150,
    min_length: int = 50,
    chunk_size: int = 1024
) -> Dict:
    """
    Summarize long text using hierarchical summarization (map-reduce).

    For texts longer than chunk_size, summarize in chunks then summarize the summaries.

    Args:
        text: Text to summarize
        max_length: Maximum summary length
        min_length: Minimum summary length
        chunk_size: Chunk size for long texts

    Returns:
        Dict with summarized text and metadata
    """
    start_time = time.time()

    try:
        # If text is short, just summarize
        if len(text) <= chunk_size:
            return summarize_text(text, max_length, min_length)

        # For long texts, use hierarchical summarization
        logger.info(f"Text length {len(text)} > {chunk_size}. Using hierarchical summarization.")

        # Split into chunks
        chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        logger.info(f"Split into {len(chunks)} chunks")

        # Summarize each chunk
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            summary = summarize_text(chunk, max_length//2, min_length//2)
            if summary["status"] == "success":
                chunk_summaries.append(summary["summary"])
            else:
                chunk_summaries.append(chunk[:max_length])

        # Combine chunk summaries
        combined = " ".join(chunk_summaries)

        # Summarize the combined summaries
        final_summary_result = summarize_text(combined, max_length, min_length)

        elapsed = time.time() - start_time

        return {
            "original": text,
            "summary": final_summary_result.get("summary", ""),
            "original_length": len(text),
            "summary_length": len(final_summary_result.get("summary", "")),
            "compression_ratio": round(len(final_summary_result.get("summary", "")) / len(text), 2),
            "time_seconds": round(elapsed, 2),
            "model": "google-t5/t5-base",
            "num_chunks": len(chunks),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Hierarchical summarization error: {str(e)}")
        return {
            "original": text,
            "summary": "",
            "error": str(e),
            "status": "error"
        }
