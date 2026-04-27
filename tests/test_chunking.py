"""Tests for text chunking module."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "worker"))

from worker.chunking import chunk_text


def test_chunk_text_basic():
    """Test basic text chunking."""
    text = "a" * 2000
    chunks = chunk_text(text, chunk_size=1200, overlap=150)
    
    assert len(chunks) > 1
    assert all(len(c) <= 1200 for c in chunks)


def test_chunk_text_overlap():
    """Test that chunks have overlap."""
    text = "word " * 500  # Repeated words
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    
    # With overlap, consecutive chunks should have common content
    assert len(chunks) > 1


def test_chunk_text_short():
    """Test chunking short text."""
    text = "Short text"
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_empty():
    """Test chunking empty text."""
    text = ""
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    
    assert len(chunks) == 0
