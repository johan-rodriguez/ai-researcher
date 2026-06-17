import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from langchain_core.documents import Document
from backend.main import app

class TestMainAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        
    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        
    @patch("backend.main.arxiv_search")
    def test_search_papers_success(self, mock_arxiv_search):
        # Setup mock
        mock_arxiv_search.invoke.return_value = [
            {"title": "Paper 1", "authors": ["A1"], "summary": "S1", "pdf_url": "url1"},
            {"title": "Paper 2", "authors": ["A2"], "summary": "S2", "pdf_url": "url2"}
        ]
        
        # Call search
        response = self.client.post("/search", json={"query": "test query", "max_results": 2})
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        results = response.json()
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "Paper 1")
        mock_arxiv_search.invoke.assert_called_once_with({"query": "test query"})
        
    @patch("backend.main.pdf_downloader_and_parser")
    @patch("backend.main.index_paper")
    @patch("backend.main.summarize_paper")
    def test_summarize_success(self, mock_summarize, mock_index, mock_pdf_tool):
        # Setup mocks
        mock_pdf_tool.invoke.return_value = [Document(page_content="test doc")]
        mock_index.return_value = 1
        mock_summarize.return_value = "## Background\nTest summary"
        
        # Call summarize
        response = self.client.post("/summarize", json={
            "pdf_url": "http://arxiv.org/pdf/1234.pdf",
            "paper_id": "1234"
        })
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["summary"], "## Background\nTest summary")
        self.assertEqual(data["chunks_indexed"], 1)
        mock_pdf_tool.invoke.assert_called_once_with({
            "pdf_url": "http://arxiv.org/pdf/1234.pdf",
            "filename": "1234.pdf"
        })
        mock_index.assert_called_once()
        mock_summarize.assert_called_once()
        
    @patch("backend.main.check_paper_exists")
    @patch("backend.main.get_vector_store")
    @patch("backend.main.chat_stream_generator")
    def test_chat_success(self, mock_chat_stream, mock_get_store, mock_check_exists):
        # Setup mocks
        mock_check_exists.return_value = True
        
        # Mock vector store similarity search
        mock_store = MagicMock()
        mock_store.similarity_search.return_value = [Document(page_content="grounding context")]
        mock_get_store.return_value = mock_store
        
        # Mock async stream generator
        async def mock_generator(*args, **kwargs):
            yield "this "
            yield "is "
            yield "an "
            yield "answer"
        mock_chat_stream.return_value = mock_generator()
        
        # Call chat
        response = self.client.post("/chat", json={
            "question": "what is this?",
            "paper_id": "1234"
        })
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.text, "this is an answer")
        mock_check_exists.assert_called_once_with("1234")
        mock_store.similarity_search.assert_called_once_with("what is this?", k=4)

    @patch("backend.main.check_paper_exists")
    def test_chat_not_found(self, mock_check_exists):
        mock_check_exists.return_value = False
        
        response = self.client.post("/chat", json={
            "question": "what is this?",
            "paper_id": "nonexistent"
        })
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("has not been indexed", response.json()["detail"])

