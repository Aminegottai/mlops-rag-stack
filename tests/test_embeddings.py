"""Tests for embeddings module."""
import sys
from pathlib import Path

# Add services to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "api"))
sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "worker"))

def test_api_embeddings():
    """Test API embeddings module."""
    from app.embeddings import embed_texts
    
    texts = ["Hello world", "MLflow tracking"]
    vecs = embed_texts(texts)
    
    assert len(vecs) == 2
    assert len(vecs[0]) == 384  # all-MiniLM-L6-v2 dimension
    assert isinstance(vecs[0][0], float)


def test_worker_embeddings():
    """Test worker embeddings module."""
    from worker.embeddings import embed_texts
    
    texts = ["Hello world"]
    vecs = embed_texts(texts)
    
    assert len(vecs) == 1
    assert len(vecs[0]) == 384


def test_embeddings_normalized():
    """Test that embeddings are normalized."""
    from app.embeddings import embed_texts
    
    text = "Test normalization"
    vec = embed_texts([text])[0]
    
    # Check L2 norm is close to 1
    norm = sum(v ** 2 for v in vec) ** 0.5
    assert 0.99 < norm < 1.01
