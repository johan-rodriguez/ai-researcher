import os
from typing import List
from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from backend.tools import arxiv_search, pdf_downloader_and_parser

def get_agent() -> AgentExecutor:
    """Create and configure the LangChain AgentExecutor for the researcher agent.
    
    Reads model configuration from the environment:
    - OLLAMA_BASE_URL (default: http://localhost:11434)
    - OLLAMA_MODEL (default: llama3:8b)
    """
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model_name = os.getenv("OLLAMA_MODEL", "llama3:8b")
    
    # Initialize the local LLM
    llm = ChatOllama(
        base_url=base_url,
        model=model_name,
        temperature=0.0
    )
    
    # Define system instructions for tool calling
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a rigorous scientific researcher. You help users search, analyze, and "
            "summarize scientific literature. You have access to tools that search ArXiv and "
            "download/parse academic PDFs. Autonomously choose the appropriate tool based on "
            "the user's query. Ground all answers strictly in facts from the source papers."
        )),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
    
    # Set of tools available to the agent
    tools = [arxiv_search, pdf_downloader_and_parser]
    
    # Assemble the tool calling agent
    agent = create_tool_calling_agent(llm, tools, prompt)
    
    # Return the executor
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True
    )


def summarize_paper(chunks: List[Document]) -> str:
    """Summarize a list of document chunks using a Map-Reduce pipeline.
    
    Returns a structured Markdown report with sections:
    - Background
    - Methodology
    - Key Contributions
    - Future Work
    """
    if not chunks:
        return "Error: No document chunks provided for summarization."
        
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model_name = os.getenv("OLLAMA_MODEL", "llama3:8b")
    
    # Initialize LLM
    llm = ChatOllama(
        base_url=base_url,
        model=model_name,
        temperature=0.0
    )
    
    # 1. Map Step: Extract key concepts from single chunk
    map_template = (
        "You are an assistant scientific researcher. Write a concise summary extracting the key concepts, "
        "methodologies, and results from the following section of a scientific paper:\n\n"
        "{context}\n\n"
        "Summary:"
    )
    map_prompt = PromptTemplate.from_template(map_template)
    map_chain = map_prompt | llm | StrOutputParser()
    
    try:
        # Process chunks in parallel using LangChain batch execution
        inputs = [{"context": chunk.page_content} for chunk in chunks]
        partial_summaries = map_chain.batch(inputs)
        
        # Combine summaries
        combined_text = "\n\n".join(partial_summaries)
        
        # 2. Reduce Step: Consolidate partial summaries into structured Markdown
        reduce_template = (
            "You are a senior scientific editor. Consolidate the following partial summaries of a research paper "
            "into a unified, comprehensive Markdown report. You must structure the report with the following "
            "exact section headers:\n"
            "## Background\n"
            "## Methodology\n"
            "## Key Contributions\n"
            "## Future Work\n\n"
            "Partial summaries:\n"
            "{partial_summaries}\n\n"
            "Markdown Report:"
        )
        reduce_prompt = PromptTemplate.from_template(reduce_template)
        reduce_chain = reduce_prompt | llm | StrOutputParser()
        
        summary_report = reduce_chain.invoke({"partial_summaries": combined_text})
        return summary_report
        
    except Exception as e:
        return f"Error during summarization: {str(e)}"

