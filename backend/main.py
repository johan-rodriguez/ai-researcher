import os
import logging
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from backend.tools import arxiv_search, pdf_downloader_and_parser
from backend.agent import summarize_paper
from backend.vector_store import get_vector_store, index_paper

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Autonomous AI Paper Researcher API")


@app.middleware("http")
async def add_langsmith_tracing(request: Request, call_next):
    """Dynamically applies LangSmith tracing environment variables from request headers."""
    api_key = request.headers.get("x-langchain-api-key")
    project = request.headers.get("x-langchain-project")
    tracing = request.headers.get("x-langchain-tracing")
    
    # Store original values to restore them after request handles
    old_api_key = os.environ.get("LANGCHAIN_API_KEY")
    old_project = os.environ.get("LANGCHAIN_PROJECT")
    old_tracing = os.environ.get("LANGCHAIN_TRACING_V2")
    
    if api_key:
        os.environ["LANGCHAIN_API_KEY"] = api_key
    if project:
        os.environ["LANGCHAIN_PROJECT"] = project
    if tracing:
        os.environ["LANGCHAIN_TRACING_V2"] = tracing
        
    try:
        response = await call_next(request)
        return response
    finally:
        # Restore original env variables to prevent leak across requests
        if old_api_key is not None:
            os.environ["LANGCHAIN_API_KEY"] = old_api_key
        else:
            os.environ.pop("LANGCHAIN_API_KEY", None)
            
        if old_project is not None:
            os.environ["LANGCHAIN_PROJECT"] = old_project
        else:
            os.environ.pop("LANGCHAIN_PROJECT", None)
            
        if old_tracing is not None:
            os.environ["LANGCHAIN_TRACING_V2"] = old_tracing
        else:
            os.environ.pop("LANGCHAIN_TRACING_V2", None)



# Request/Response schemas
class SearchRequest(BaseModel):
    query: str
    max_results: int = Field(default=5, ge=1, le=20)


class SummarizeRequest(BaseModel):
    pdf_url: str
    paper_id: str


class ChatRequest(BaseModel):
    question: str
    paper_id: str


def check_paper_exists(paper_id: str) -> bool:
    """Check if the vector DB collection exists and contains document chunks."""
    backend = os.getenv("VECTOR_DB_BACKEND", "chroma").lower()
    try:
        vector_store = get_vector_store(paper_id)
        if backend == "qdrant":
            client = vector_store.client
            info = client.get_collection(paper_id)
            return info.points_count > 0
        else:
            # Chroma: get() returns dict with list of ids
            data = vector_store.get()
            return data and len(data.get("ids", [])) > 0
    except Exception as e:
        logger.warning(f"Error checking paper existence for {paper_id}: {e}")
        return False


async def chat_stream_generator(question: str, context: str):
    """Asynchronously streams model responses grounded in paper context."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model_name = os.getenv("OLLAMA_MODEL", "llama3:8b")
    
    llm = ChatOllama(
        base_url=base_url,
        model=model_name,
        temperature=0.0
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a rigorous scientific researcher. Answer the user's question grounded strictly "
            "in the provided paper context. If the answer cannot be found in the context, say that "
            "you cannot find the answer in the paper.\n\nContext:\n{context}"
        )),
        ("human", "{question}")
    ])
    
    chain = prompt | llm | StrOutputParser()
    async for chunk in chain.astream({"context": context, "question": question}):
        yield chunk


@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    """Verify application health."""
    return {"status": "ok"}


@app.post("/search")
def search_papers(request: SearchRequest):
    """Query ArXiv for academic publications."""
    try:
        # Use arxiv_search tool to perform search
        results = arxiv_search.invoke({"query": request.query})
        # Respect max_results constraint
        return results[:request.max_results]
    except Exception as e:
        logger.error(f"Search endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/summarize")
def summarize_paper_endpoint(request: SummarizeRequest):
    """Download, parse, index, and generate map-reduce summaries for a PDF."""
    filename = f"{request.paper_id}.pdf"
    
    try:
        # 1. Download and parse paper
        chunks = pdf_downloader_and_parser.invoke({
            "pdf_url": request.pdf_url,
            "filename": filename
        })
        
        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to download or parse PDF content. PDF may be corrupt or blocked."
            )
            
        # 2. Dynamic Vector DB Hot Indexing
        chunks_indexed = index_paper(chunks, request.paper_id)
        
        # 3. Map-Reduce Summarization
        summary = summarize_paper(chunks)
        
        return {
            "summary": summary,
            "chunks_indexed": chunks_indexed
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Summarize endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/chat")
def chat_with_paper(request: ChatRequest):
    """Initiates a streamed session answering questions grounded in the indexed paper."""
    # Verify paper is indexed first
    if not check_paper_exists(request.paper_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paper with ID '{request.paper_id}' has not been indexed or does not exist."
        )
        
    try:
        vector_store = get_vector_store(request.paper_id)
        # Search the top 4 most relevant chunks
        docs = vector_store.similarity_search(request.question, k=4)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Stream the model response
        return StreamingResponse(
            chat_stream_generator(request.question, context),
            media_type="text/event-stream"
        )
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/chroma/collections")
def list_chroma_collections():
    """List all collections in the Chroma database along with metadata/count."""
    backend = os.getenv("VECTOR_DB_BACKEND", "chroma").lower()
    if backend != "chroma":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Active backend is not Chroma. This visualizer only supports Chroma DB."
        )
    try:
        import chromadb
        data_dir = os.getenv("DATA_DIR", "/data")
        persist_dir = os.path.join(data_dir, "chroma")
        client = chromadb.PersistentClient(path=persist_dir)
        collections = client.list_collections()
        
        result = []
        for col in collections:
            result.append({
                "name": col.name,
                "count": col.count()
            })
        return result
    except Exception as e:
        logger.error(f"Error listing collections: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/chroma/collections/{collection_name}")
def get_chroma_collection_details(collection_name: str):
    """Retrieve document details (ids, metadatas, document contents) from a collection."""
    backend = os.getenv("VECTOR_DB_BACKEND", "chroma").lower()
    if backend != "chroma":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Active backend is not Chroma."
        )
    try:
        import chromadb
        data_dir = os.getenv("DATA_DIR", "/data")
        persist_dir = os.path.join(data_dir, "chroma")
        client = chromadb.PersistentClient(path=persist_dir)
        
        try:
            col = client.get_collection(collection_name)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found."
            )
            
        # Retrieve all items (excluding embeddings for size reasons)
        data = col.get(include=["documents", "metadatas"])
        
        return {
            "name": collection_name,
            "count": col.count(),
            "ids": data.get("ids", []),
            "documents": data.get("documents", []),
            "metadatas": data.get("metadatas", [])
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error fetching collection details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.delete("/chroma/collections/{collection_name}")
def delete_chroma_collection(collection_name: str):
    """Delete a collection from Chroma database."""
    backend = os.getenv("VECTOR_DB_BACKEND", "chroma").lower()
    if backend != "chroma":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Active backend is not Chroma."
        )
    try:
        import chromadb
        data_dir = os.getenv("DATA_DIR", "/data")
        persist_dir = os.path.join(data_dir, "chroma")
        client = chromadb.PersistentClient(path=persist_dir)
        
        try:
            client.delete_collection(collection_name)
            return {"status": "deleted", "collection_name": collection_name}
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' could not be deleted or does not exist: {e}"
            )
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error deleting collection: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

