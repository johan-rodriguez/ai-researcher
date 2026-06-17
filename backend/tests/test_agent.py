import unittest
from unittest.mock import MagicMock, patch
from langchain_classic.agents import AgentExecutor
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from backend.agent import get_agent, summarize_paper

class TestAgentCore(unittest.TestCase):
    @patch("backend.agent.ChatOllama")
    def test_get_agent_initialization(self, mock_chat_ollama):
        # Setup mock for ChatOllama instance
        mock_llm = MagicMock()
        mock_chat_ollama.return_value = mock_llm
        
        # Instantiate agent executor
        agent_executor = get_agent()
        
        # Verify ChatOllama was called with the defaults
        mock_chat_ollama.assert_called_once()
        args, kwargs = mock_chat_ollama.call_args
        self.assertEqual(kwargs.get("model"), "llama3:8b")
        
        # Assert type and structure of output
        self.assertIsInstance(agent_executor, AgentExecutor)
        self.assertEqual(len(agent_executor.tools), 2)
        tool_names = [tool.name for tool in agent_executor.tools]
        self.assertIn("arxiv_search", tool_names)
        self.assertIn("pdf_downloader_and_parser", tool_names)
        
    @patch("backend.agent.ChatOllama")
    @patch("backend.agent.os.getenv")
    def test_get_agent_env_override(self, mock_getenv, mock_chat_ollama):
        # Setup environment variables override
        def getenv_side_effect(key, default=None):
            if key == "OLLAMA_BASE_URL":
                return "http://custom-ollama:11434"
            if key == "OLLAMA_MODEL":
                return "mistral:7b"
            return default
        mock_getenv.side_effect = getenv_side_effect
        
        # Setup mock for ChatOllama instance
        mock_llm = MagicMock()
        mock_chat_ollama.return_value = mock_llm
        
        # Instantiate agent executor
        agent_executor = get_agent()
        
        # Verify ChatOllama configuration matches overridden values
        mock_chat_ollama.assert_called_once_with(
            base_url="http://custom-ollama:11434",
            model="mistral:7b",
            temperature=0.0
        )


class TestMapReduceSummarizer(unittest.TestCase):
    def test_summarize_paper_empty_chunks(self):
        # Assert empty chunks returns clean error string
        result = summarize_paper([])
        self.assertEqual(result, "Error: No document chunks provided for summarization.")
        
    @patch("backend.agent.ChatOllama")
    def test_summarize_paper_success(self, mock_chat_ollama):
        # Mock LLM instance
        mock_llm = MagicMock()
        mock_chat_ollama.return_value = mock_llm
        
        # Mock batch response for map step
        mock_map_response1 = AIMessage(content="Summary segment 1")
        mock_map_response2 = AIMessage(content="Summary segment 2")
        mock_llm.batch.return_value = [mock_map_response1, mock_map_response2]
        
        # Mock invoke/direct call response for reduce step
        mock_reduce_response = AIMessage(content=(
            "## Background\n"
            "Background info here.\n"
            "## Methodology\n"
            "Methodology info here.\n"
            "## Key Contributions\n"
            "Key contributions here.\n"
            "## Future Work\n"
            "Future work here."
        ))
        mock_llm.return_value = mock_reduce_response
        mock_llm.invoke.return_value = mock_reduce_response
        
        # Execute summarization
        chunks = [
            Document(page_content="Section 1 contents"),
            Document(page_content="Section 2 contents")
        ]
        result = summarize_paper(chunks)
        
        # Assertions
        self.assertIn("## Background", result)
        self.assertIn("## Methodology", result)
        self.assertIn("## Key Contributions", result)
        self.assertIn("## Future Work", result)
        self.assertTrue(mock_llm.called)



