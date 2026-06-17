import unittest
from unittest.mock import MagicMock, patch
from langchain_core.documents import Document
from backend.vector_store import get_vector_store, index_paper

class TestVectorStore(unittest.TestCase):
    @patch("backend.vector_store.OllamaEmbeddings")
    @patch("backend.vector_store.Chroma")
    def test_get_vector_store_chroma_default(self, mock_chroma, mock_embeddings):
        # Setup mocks
        mock_emb_instance = MagicMock()
        mock_embeddings.return_value = mock_emb_instance
        
        mock_chroma_instance = MagicMock()
        mock_chroma.return_value = mock_chroma_instance
        
        # Retrieve vector store
        store = get_vector_store("paper-123")
        
        # Verify chroma was initialized correctly
        mock_chroma.assert_called_once()
        args, kwargs = mock_chroma.call_args
        self.assertEqual(kwargs.get("collection_name"), "paper-123")
        self.assertEqual(kwargs.get("embedding_function"), mock_emb_instance)
        
    @patch("backend.vector_store.OllamaEmbeddings")
    @patch("backend.vector_store.Qdrant")
    @patch("backend.vector_store.QdrantClient")
    @patch("backend.vector_store.os.getenv")
    def test_get_vector_store_qdrant(self, mock_getenv, mock_qdrant_client, mock_qdrant, mock_embeddings):
        # Override backend env var to qdrant
        def getenv_side_effect(key, default=None):
            if key == "VECTOR_DB_BACKEND":
                return "qdrant"
            if key == "VECTOR_DB_HOST":
                return "qdrant-host"
            return default
        mock_getenv.side_effect = getenv_side_effect
        
        # Setup mocks
        mock_emb_instance = MagicMock()
        mock_embeddings.return_value = mock_emb_instance
        
        mock_qdrant_instance = MagicMock()
        mock_qdrant.return_value = mock_qdrant_instance
        
        # Retrieve vector store
        store = get_vector_store("paper-123")
        
        # Verify qdrant client and store initialization
        mock_qdrant_client.assert_called_once_with(host="qdrant-host", port=6333)
        mock_qdrant.assert_called_once()
        args, kwargs = mock_qdrant.call_args
        self.assertEqual(kwargs.get("collection_name"), "paper-123")
        
    @patch("backend.vector_store.get_vector_store")
    def test_index_paper_success(self, mock_get_vector_store):
        # Setup mocks
        mock_store = MagicMock()
        mock_get_vector_store.return_value = mock_store
        
        # Run indexing
        chunks = [
            Document(page_content="chunk 1 text"),
            Document(page_content="chunk 2 text")
        ]
        indexed_count = index_paper(chunks, "paper-789")
        
        # Assertions
        self.assertEqual(indexed_count, 2)
        mock_get_vector_store.assert_called_once_with("paper-789")
        mock_store.add_documents.assert_called_once_with(
            chunks,
            ids=["paper-789_chunk_0", "paper-789_chunk_1"]
        )
        
    def test_index_paper_empty_chunks(self):
        indexed_count = index_paper([], "paper-abc")
        self.assertEqual(indexed_count, 0)
