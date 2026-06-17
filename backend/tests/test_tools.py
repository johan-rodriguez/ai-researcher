import unittest
from unittest.mock import MagicMock, patch
import pytest
import datetime
from backend.tools import arxiv_search, pdf_downloader_and_parser
from langchain_core.documents import Document

class TestArxivSearch(unittest.TestCase):
    @patch("backend.tools.time.sleep")
    @patch("backend.tools.arxiv.Client")
    @patch("backend.tools.arxiv.Search")
    def test_arxiv_search_success(self, mock_search, mock_client_class, mock_sleep):
        # Setup mocks
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock result items
        mock_result1 = MagicMock()
        mock_result1.title = "Attention Is All You Need"
        mock_result1.authors = [MagicMock(name="Ashish Vaswani"), MagicMock(name="Noam Shazeer")]
        mock_result1.authors[0].name = "Ashish Vaswani"
        mock_result1.authors[1].name = "Noam Shazeer"
        mock_result1.summary = "The dominant sequence transduction models are based on complex recurrent..."
        mock_result1.pdf_url = "https://arxiv.org/pdf/1706.03762v7"
        mock_result1.published = datetime.datetime(2017, 6, 12)
        
        mock_client.results.return_value = [mock_result1]
        
        # Run search
        results = arxiv_search.invoke({"query": "transformer attention"})
        
        # Assertions
        mock_sleep.assert_called_once_with(3)
        mock_search.assert_called_once()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Attention Is All You Need")
        self.assertEqual(results[0]["authors"], ["Ashish Vaswani", "Noam Shazeer"])
        self.assertEqual(results[0]["pdf_url"], "https://arxiv.org/pdf/1706.03762v7")
        
    @patch("backend.tools.time.sleep")
    @patch("backend.tools.arxiv.Client")
    @patch("backend.tools.arxiv.Search")
    def test_arxiv_search_no_results(self, mock_search, mock_client_class, mock_sleep):
        # Setup mocks
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.results.return_value = []
        
        # Assert ValueError is raised when no results found
        with self.assertRaises(ValueError) as context:
            arxiv_search.invoke({"query": "nonexistent_query_12345"})
            
        self.assertIn("No results found for query", str(context.exception))
        
    @patch("backend.tools.time.sleep")
    @patch("backend.tools.arxiv.Client")
    @patch("backend.tools.arxiv.Search")
    def test_arxiv_search_api_failure(self, mock_search, mock_client_class, mock_sleep):
        # Setup mocks to raise an exception
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.results.side_effect = Exception("Connection error")
        
        # Assert RuntimeError is raised when API fails
        with self.assertRaises(RuntimeError) as context:
            arxiv_search.invoke({"query": "transformer"})
            
        self.assertIn("ArXiv API search failed", str(context.exception))


class TestPdfDownloaderAndParser(unittest.TestCase):
    @patch("backend.tools.requests.get")
    @patch("backend.tools.PyPDFLoader")
    @patch("backend.tools.os.makedirs")
    @patch("backend.tools.open", new_callable=unittest.mock.mock_open)
    def test_pdf_downloader_and_parser_success(self, mock_open_file, mock_makedirs, mock_loader_class, mock_get):
        # Mock requests.get
        mock_response = MagicMock()
        mock_response.content = b"pdf content"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        
        # Mock PyPDFLoader
        mock_loader = MagicMock()
        mock_doc1 = Document(page_content="This is the first page of the paper.", metadata={"page": 0})
        mock_doc2 = Document(page_content="This is the second page.", metadata={"page": 1})
        mock_loader.load.return_value = [mock_doc1, mock_doc2]
        mock_loader_class.return_value = mock_loader
        
        # Run downloader and parser
        results = pdf_downloader_and_parser.invoke({"pdf_url": "https://arxiv.org/pdf/1706.03762v7.pdf", "filename": "test.pdf"})
        
        # Assertions
        mock_get.assert_called_once_with("https://arxiv.org/pdf/1706.03762v7.pdf", timeout=30)
        mock_loader_class.assert_called_once()
        self.assertTrue(len(results) > 0)
        self.assertIsInstance(results[0], Document)

    @patch("backend.tools.requests.get")
    @patch("backend.tools.os.makedirs")
    def test_pdf_downloader_and_parser_http_error(self, mock_makedirs, mock_get):
        # Mock requests.get to fail
        mock_get.side_effect = Exception("HTTP 404 Not Found")
        
        # Run downloader and parser
        results = pdf_downloader_and_parser.invoke({"pdf_url": "https://arxiv.org/pdf/nonexistent.pdf", "filename": "test.pdf"})
        
        # Assertions
        self.assertEqual(results, [])

    @patch("backend.tools.requests.get")
    @patch("backend.tools.PyPDFLoader")
    @patch("backend.tools.os.makedirs")
    @patch("backend.tools.open", new_callable=unittest.mock.mock_open)
    def test_pdf_downloader_and_parser_corrupt_pdf(self, mock_open_file, mock_makedirs, mock_loader_class, mock_get):
        # Mock requests.get to succeed
        mock_response = MagicMock()
        mock_response.content = b"corrupt content"
        mock_get.return_value = mock_response
        
        # Mock PyPDFLoader load to return empty list (corrupt PDF)
        mock_loader = MagicMock()
        mock_loader.load.return_value = []
        mock_loader_class.return_value = mock_loader
        
        # Run downloader and parser
        results = pdf_downloader_and_parser.invoke({"pdf_url": "https://arxiv.org/pdf/corrupt.pdf", "filename": "test.pdf"})
        
        # Assertions
        self.assertEqual(results, [])

