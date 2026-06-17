import time
import os
import logging
from typing import Any, Dict, List
import arxiv
import requests
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

@tool
def arxiv_search(query: str) -> List[Dict[str, Any]]:
    """Search ArXiv for scientific papers matching the query.
    
    The results are sorted by the most recent publication date.
    Returns a list of dicts, where each dict represents a paper and contains:
    - title (str)
    - authors (list of strings)
    - summary (str)
    - pdf_url (str)
    """
    # Respect rate limit of 3 seconds
    time.sleep(3)
    
    try:
        client = arxiv.Client()
        search = arxiv.Search(
            query=query,
            max_results=10,
            sort_by=arxiv.SortCriterion.Relevance
        )
        
        results = list(client.results(search))
        if not results:
            raise ValueError(f"No results found for query: {query}")
        
        # Sort locally by publication/submitted date descending (newest first)
        results.sort(key=lambda x: x.published, reverse=True)
        
        papers = []
        for result in results:
            papers.append({
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "summary": result.summary,
                "pdf_url": result.pdf_url
            })
        return papers
        
    except Exception as e:
        if isinstance(e, ValueError):
            raise e
        raise RuntimeError(f"ArXiv API search failed: {str(e)}")


@tool
def pdf_downloader_and_parser(pdf_url: str, filename: str) -> List[Document]:
    """Download a PDF from the given URL to local storage and parse/split it into chunks.
    
    Returns a list of Document chunks.
    If the download fails or the PDF is corrupt, logs a warning and returns an empty list.
    """
    data_dir = os.getenv("DATA_DIR", "/data")
    papers_dir = os.path.join(data_dir, "papers")
    os.makedirs(papers_dir, exist_ok=True)
    file_path = os.path.join(papers_dir, filename)
    
    try:
        logger.info(f"Downloading PDF from {pdf_url} to {file_path}")
        response = requests.get(pdf_url, timeout=30)
        response.raise_for_status()
        with open(file_path, "wb") as f:
            f.write(response.content)
    except Exception as e:
        logger.warning(f"Failed to download PDF from {pdf_url}: {e}")
        return []
        
    try:
        logger.info(f"Parsing PDF from {file_path}")
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        if not docs:
            logger.warning(f"Corrupt or empty PDF: {file_path}")
            return []
            
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", " "]
        )
        chunks = splitter.split_documents(docs)
        return chunks
    except Exception as e:
        logger.warning(f"Failed to parse PDF {file_path}: {e}")
        return []

