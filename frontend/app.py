import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure page settings
st.set_page_config(
    page_title="AI Paper Researcher",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Custom Card Design */
    .paper-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .paper-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
        border-color: rgba(99, 102, 241, 0.4);
    }
    
    .paper-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #6366F1;
        margin-bottom: 8px;
    }
    
    .paper-authors {
        font-style: italic;
        font-size: 0.95rem;
        color: #A5F3FC;
        margin-bottom: 12px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .status-online {
        background-color: rgba(16, 185, 129, 0.2);
        color: #10B981;
        border: 1px solid #10B981;
    }
    
    .status-offline {
        background-color: rgba(239, 68, 68, 0.2);
        color: #EF4444;
        border: 1px solid #EF4444;
    }
    
    .disclaimer {
        font-size: 0.85rem;
        color: #9CA3AF;
        border-left: 3px solid #F59E0B;
        padding-left: 10px;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Read environment variables
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Initialize Session States
if "search_results" not in st.session_state:
    st.session_state.search_results = []
if "current_summary" not in st.session_state:
    st.session_state.current_summary = None
if "current_paper_id" not in st.session_state:
    st.session_state.current_paper_id = None
if "search_query" not in st.session_state:
    st.session_state.search_query = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "langsmith_api_key" not in st.session_state:
    st.session_state.langsmith_api_key = os.getenv("LANGCHAIN_API_KEY", "")
if "langsmith_project" not in st.session_state:
    st.session_state.langsmith_project = os.getenv("LANGCHAIN_PROJECT", "local-ai-researcher")


# Helper: Check Backend Health
def get_backend_health() -> bool:
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=3)
        return response.status_code == 200 and response.json().get("status") == "ok"
    except Exception:
        return False


# --- SIDEBAR PANEL ---
st.sidebar.title("🔬 Navigation & Controls")

# Backend connection monitor
backend_online = get_backend_health()
if backend_online:
    st.sidebar.markdown(
        '<div class="status-badge status-online">Backend Engine: Online 🟢</div>',
        unsafe_allow_html=True
    )
else:
    st.sidebar.markdown(
        '<div class="status-badge status-offline">Backend Engine: Offline 🔴</div>',
        unsafe_allow_html=True
    )

st.sidebar.markdown("---")

# Query Search Forms
search_query = st.sidebar.text_input("ArXiv Query Search", value=st.session_state.search_query)
max_results = st.sidebar.slider("Maximum Results", min_value=1, max_value=20, value=5)

st.sidebar.markdown("---")

# LangSmith Configuration Panel
with st.sidebar.expander("🛠️ LangSmith Configuration", expanded=False):
    langsmith_api_key = st.text_input(
        "LANGCHAIN_API_KEY",
        type="password",
        value=st.session_state.get("langsmith_api_key", ""),
        help="Optional API key override for LangSmith observability."
    )
    langsmith_project = st.text_input(
        "LANGCHAIN_PROJECT",
        value=st.session_state.get("langsmith_project", "local-ai-researcher"),
        help="Target project container for tracing metrics."
    )
    if st.button("Apply Config", use_container_width=True):
        st.session_state.langsmith_api_key = langsmith_api_key
        st.session_state.langsmith_project = langsmith_project
        st.success("Configuration saved for session!")

st.sidebar.markdown("---")

# Disclaimer Box
st.sidebar.markdown(
    '<div class="disclaimer"><strong>Disclaimer:</strong> AI-generated summaries may contain inaccuracies. '
    'Always consult the original publication.</div>',
    unsafe_allow_html=True
)


# --- MAIN PANEL ---
st.title("🔬 Autonomous AI Paper Researcher")

tab_assistant, tab_explorer = st.tabs(["🔬 Search & Assistant", "🗂️ Chroma DB Explorer"])

with tab_assistant:
    st.write("Search publications on ArXiv, generate dynamic Map-Reduce summaries, and query papers offline using local LLMs.")
    
    # Trigger search
    if st.sidebar.button("Search Papers", use_container_width=True):
        if not search_query.strip():
            st.warning("Please enter a valid search term.")
        elif not backend_online:
            st.error("Cannot query ArXiv: Backend service is currently offline.")
        else:
            st.session_state.search_query = search_query
            with st.spinner("Searching ArXiv database..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/search",
                        json={"query": search_query, "max_results": max_results},
                        timeout=15
                    )
                    if response.status_code == 200:
                        st.session_state.search_results = response.json()
                        if not st.session_state.search_results:
                            st.info("No matching papers found.")
                    else:
                        st.error(f"Search API returned error code {response.status_code}: {response.text}")
                except Exception as e:
                    st.error(f"Failed to connect to backend: {e}")
    
    # Render search results
    if st.session_state.search_results:
        st.subheader(f"Search Results for: '{st.session_state.search_query}'")
        
        for paper in st.session_state.search_results:
            # Extract ID from PDF URL
            pdf_url = paper["pdf_url"]
            paper_id = pdf_url.split("/")[-1].split(".pdf")[0]
            
            # HTML Styled Card
            authors_str = ", ".join(paper["authors"])
            st.markdown(f"""
            <div class="paper-card">
                <div class="paper-title">{paper["title"]}</div>
                <div class="paper-authors">By: {authors_str}</div>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns([4, 1])
            with col1:
                with st.expander("Show Abstract"):
                    st.write(paper["summary"])
                    st.markdown(f"**PDF Link**: [Open ArXiv]({pdf_url})")
                    
            with col2:
                # Button to trigger PDF Ingestion and Map-Reduce summaries
                if st.button("Summarize", key=f"sum_{paper_id}", use_container_width=True):
                    if not backend_online:
                        st.error("Backend is offline.")
                    else:
                        with st.spinner("Downloading PDF & compiling Map-Reduce summary (takes 10-30s)..."):
                            try:
                                headers = {}
                                if st.session_state.get("langsmith_api_key"):
                                    headers["x-langchain-api-key"] = st.session_state.langsmith_api_key
                                    headers["x-langchain-project"] = st.session_state.get("langsmith_project", "local-ai-researcher")
                                    headers["x-langchain-tracing"] = "true"
                                response = requests.post(
                                    f"{BACKEND_URL}/summarize",
                                    json={"pdf_url": pdf_url, "paper_id": paper_id},
                                    headers=headers,
                                    timeout=120
                                )
                                if response.status_code == 200:
                                    result_data = response.json()
                                    st.session_state.current_summary = result_data["summary"]
                                    st.session_state.current_paper_id = paper_id
                                    st.session_state.chat_history = []  # Reset chat history for new paper
                                    st.success(f"Compilation finished! Chunks indexed: {result_data['chunks_indexed']}")
                                else:
                                    st.error(f"Summarize API error: {response.text}")
                            except Exception as e:
                                st.error(f"Failed to process summarization: {e}")
    
    # Display Summary Report & Chat Tab
    if st.session_state.current_summary:
        st.markdown("---")
        
        # Render using Tabs to separate summary from active grounded chat
        tab1, tab2 = st.tabs(["📝 Paper Summary", "💬 Chat with Paper"])
        
        with tab1:
            st.header(f"Markdown Summary: {st.session_state.current_paper_id}")
            st.markdown(st.session_state.current_summary)
            
        with tab2:
            st.header(f"Conversation: {st.session_state.current_paper_id}")
            st.write("Ask technical questions grounded in the content of the summarized paper.")
            
            # Render past conversation history
            for msg in st.session_state.chat_history:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
                    
            # Chat input box
            if prompt := st.chat_input("Ask a question about this paper..."):
                # Display user message
                with st.chat_message("user"):
                    st.write(prompt)
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                # Streaming response logic
                with st.chat_message("assistant"):
                    # Header custom configuration if present
                    headers = {}
                    if st.session_state.get("langsmith_api_key"):
                        headers["x-langchain-api-key"] = st.session_state.langsmith_api_key
                        headers["x-langchain-project"] = st.session_state.get("langsmith_project", "local-ai-researcher")
                        headers["x-langchain-tracing"] = "true"
                    
                    # Generator function to stream tokens from raw HTTP connection stream
                    def stream_chat_response():
                        try:
                            response = requests.post(
                                f"{BACKEND_URL}/chat",
                                json={"question": prompt, "paper_id": st.session_state.current_paper_id},
                                headers=headers,
                                stream=True,
                                timeout=60
                            )
                            if response.status_code == 200:
                                for chunk in response.iter_content(chunk_size=1024, decode_unicode=True):
                                    if chunk:
                                        yield chunk
                            elif response.status_code == 404:
                                yield "Error: This paper has not been indexed or the collection was deleted."
                            else:
                                yield f"Error: API returned status code {response.status_code}."
                        except Exception as e:
                            yield f"Error connecting to streaming server: {e}"
                    
                    # Stream writing
                    full_response = st.write_stream(stream_chat_response())
                    st.session_state.chat_history.append({"role": "assistant", "content": full_response})

with tab_explorer:
    st.header("🗂️ Chroma Database Explorer")
    st.write("Inspect active vector collections, view indexed document chunks, and manage stored embeddings.")
    
    if not backend_online:
        st.warning("Backend service is offline. Cannot load database statistics.")
    else:
        # Fetch collections
        try:
            col_response = requests.get(f"{BACKEND_URL}/chroma/collections", timeout=5)
            if col_response.status_code == 200:
                collections = col_response.json()
            else:
                collections = []
                st.error(f"Error fetching collections: {col_response.text}")
        except Exception as e:
            collections = []
            st.error(f"Could not connect to backend to retrieve collections: {e}")
            
        if not collections:
            st.info("No collections found in Chroma DB. Summarize some papers to populate the database.")
        else:
            # Display dropdown to choose collection
            selected_col_name = st.selectbox(
                "Select Collection to Explore",
                options=[col["name"] for col in collections],
                format_func=lambda x: next(f"{x} ({col['count']} chunks)" for col in collections if col["name"] == x)
            )
            
            if selected_col_name:
                col_details = None
                with st.spinner("Fetching collection details..."):
                    try:
                        detail_res = requests.get(f"{BACKEND_URL}/chroma/collections/{selected_col_name}", timeout=10)
                        if detail_res.status_code == 200:
                            col_details = detail_res.json()
                        else:
                            st.error(f"Failed to fetch details for {selected_col_name}: {detail_res.text}")
                    except Exception as e:
                        st.error(f"Error fetching collection details: {e}")
                
                if col_details:
                    st.markdown("### 📊 Collection Stats")
                    col_metrics_1, col_metrics_2 = st.columns(2)
                    with col_metrics_1:
                        st.metric("Total Chunks", col_details["count"])
                    with col_metrics_2:
                        if st.button("🗑️ Delete Collection", key=f"del_{selected_col_name}", type="primary"):
                            try:
                                del_res = requests.delete(f"{BACKEND_URL}/chroma/collections/{selected_col_name}", timeout=10)
                                if del_res.status_code == 200:
                                    st.success(f"Successfully deleted collection '{selected_col_name}'!")
                                    st.rerun()
                                else:
                                    st.error(f"Failed to delete collection: {del_res.text}")
                            except Exception as e:
                                st.error(f"Error deleting collection: {e}")
                    
                    st.markdown("### 📄 Document Chunks")
                    
                    # Optional filter within collection
                    chunk_search = st.text_input("Filter chunks by keyword", value="", placeholder="Type a keyword to filter chunks...")
                    
                    documents = col_details.get("documents", [])
                    ids = col_details.get("ids", [])
                    metadatas = col_details.get("metadatas", [])
                    
                    matching_indices = []
                    for idx, doc in enumerate(documents):
                        if not chunk_search or chunk_search.lower() in doc.lower():
                            matching_indices.append(idx)
                    
                    if not matching_indices:
                        st.warning("No chunks match the filter query.")
                    else:
                        st.write(f"Showing {len(matching_indices)} of {len(documents)} chunks:")
                        for idx in matching_indices:
                            chunk_id = ids[idx]
                            chunk_text = documents[idx]
                            chunk_meta = metadatas[idx] if metadatas else {}
                            
                            with st.expander(f"🔗 {chunk_id}"):
                                st.markdown("**Metadata:**")
                                st.json(chunk_meta)
                                st.markdown("**Chunk Content:**")
                                st.info(chunk_text)


