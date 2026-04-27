"""Tests for RAG module."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "services" / "api"))


def test_retrieve_diagnostics_returns_dict():
    """Test that retrieve_with_diagnostics returns expected structure."""
    from app.rag import retrieve_with_diagnostics
    
    # Mock retrieve by patching embeddings
    import unittest.mock as mock
    
    with mock.patch('app.rag.embed_texts') as mock_embed:
        # Mock query vector
        mock_embed.return_value = [[0.1, 0.2, 0.3]]
        
        with mock.patch('app.rag.get_collection') as mock_col:
            # Mock Chroma response
            mock_col.return_value.query.return_value = {
                "documents": [["chunk 1", "chunk 2"]],
                "metadatas": [[{"page": 1}, {"page": 2}]],
                "distances": [[0.1, 0.2]],
            }
            
            result = retrieve_with_diagnostics("test query", top_k=2)
            
            assert "chunks" in result
            assert "query_embedding" in result
            assert "query_embedding_dim" in result
            assert "query_embedding_norm" in result
            assert "retrieval_scores" in result
            
            assert len(result["chunks"]) == 2
            assert result["query_embedding_dim"] == 3
            assert len(result["retrieval_scores"]) == 2


def test_build_prompt_structure():
    """Test prompt building."""
    from app.rag import build_prompt
    
    chunks = [
        {"text": "First chunk content", "meta": {"filename": "doc.pdf", "page": 1, "chunk_id": "1-0"}},
        {"text": "Second chunk content", "meta": {"filename": "doc.pdf", "page": 2, "chunk_id": "2-0"}},
    ]
    
    system, user, sources = build_prompt("What is this?", chunks)
    
    assert "CONTEXT:" in user
    assert "QUESTION:" in user
    assert "What is this?" in user
    assert len(sources) == 2
    assert sources[0]["rank"] == 1
