"""
rag_pipeline.py
───────────────
Retrieval-Augmented Generation (RAG) pipeline using LangChain + ChromaDB.

Lets you ask questions about YOUR documents instead of relying on LLM
training data alone. The LLM answers using retrieved context from your docs.

Pipeline:
  [Documents] → [Split] → [Embed] → [ChromaDB]
                                          │
  [Question] → [Embed] → [Retrieve] ──────┘
                               │
                     [LLM + Context] → [Answer]

Usage:
    pip install langchain langchain-openai langchain-community chromadb python-dotenv
    python rag_pipeline.py
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

load_dotenv()

# ── Configuration ──────────────────────────────────────────────────────────────

CHROMA_DIR = "./chroma_db"   # where vector store is saved on disk
CHUNK_SIZE = 500             # characters per chunk
CHUNK_OVERLAP = 50           # overlap between chunks (preserves context)
TOP_K = 3                    # how many chunks to retrieve


# ── 1. Load Documents ─────────────────────────────────────────────────────────

def load_from_files(directory: str) -> list[Document]:
    """Load all .txt and .md files from a directory."""
    loader = DirectoryLoader(
        directory,
        glob="**/*.{txt,md}",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=True,
    )
    return loader.load()


def load_from_strings(texts: dict[str, str]) -> list[Document]:
    """
    Load documents from a Python dict (for testing/demo).
    Key = source name, Value = document text.
    """
    docs = []
    for source, content in texts.items():
        docs.append(Document(page_content=content, metadata={"source": source}))
    return docs


# ── 2. Split into Chunks ──────────────────────────────────────────────────────

def split_documents(docs: list[Document]) -> list[Document]:
    """Split documents into smaller chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"  Split {len(docs)} documents into {len(chunks)} chunks")
    return chunks


# ── 3. Embed and Store ────────────────────────────────────────────────────────

def build_vector_store(chunks: list[Document], persist: bool = True) -> Chroma:
    """Embed chunks and store in ChromaDB."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    if persist and Path(CHROMA_DIR).exists():
        print("  Loading existing vector store from disk…")
        return Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings,
        )

    print(f"  Embedding {len(chunks)} chunks…")
    db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR if persist else None,
    )
    if persist:
        db.persist()
        print(f"  Vector store saved to {CHROMA_DIR}")
    return db


# ── 4. RAG Chain ──────────────────────────────────────────────────────────────

RAG_PROMPT = ChatPromptTemplate.from_template("""
You are a helpful assistant. Answer the question using ONLY the provided context.
If the context doesn't contain enough information, say "I don't have enough information to answer that."

Context:
{context}

Question: {question}

Answer:""")


def build_rag_chain(vector_store: Chroma):
    """Build a RAG chain: retriever → prompt → LLM → output."""
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": TOP_K},
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    def format_docs(docs: list[Document]) -> str:
        """Format retrieved documents into a single context string."""
        parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            parts.append(f"[Source {i}: {source}]\n{doc.page_content}")
        return "\n\n".join(parts)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )
    return chain, retriever


def ask(chain, question: str, retriever=None) -> dict:
    """Ask a question and return the answer with sources."""
    answer = chain.invoke(question)

    sources = []
    if retriever:
        docs = retriever.invoke(question)
        sources = list({doc.metadata.get("source", "unknown") for doc in docs})

    return {"question": question, "answer": answer, "sources": sources}


# ── Demo Data ─────────────────────────────────────────────────────────────────

SAMPLE_DOCS = {
    "python_automation.txt": """
Python Automation Guide
=======================
Python is the most popular language for automation tasks.

File Automation:
- Use pathlib for cross-platform path handling
- shutil.copy(), shutil.move() for file operations
- watchdog library to monitor folder changes in real-time

Web Scraping:
- requests + BeautifulSoup for static HTML pages
- Playwright or Selenium for JavaScript-rendered pages
- Always add delays between requests (1-3 seconds) to be polite

Scheduling:
- APScheduler for in-process scheduling
- Cron jobs for system-level scheduling
- n8n for visual workflow scheduling
""",
    "n8n_guide.txt": """
n8n Automation Platform
=======================
n8n is an open-source workflow automation tool.

Key Concepts:
- Workflows: collections of connected nodes
- Triggers: start a workflow (Schedule, Webhook, Email, etc.)
- Actions: do something (HTTP Request, Slack, Database, etc.)
- Expressions: access data with {{ $json.field }} syntax

n8n vs Zapier:
- n8n is self-hosted and free (open source)
- n8n supports custom code nodes (JavaScript, Python)
- n8n can call any REST API via HTTP Request node
- Zapier is easier but costs money and has limited customization

Integration with Python:
- Execute Command node: run Python scripts directly
- HTTP Request node: call FastAPI endpoints
- Webhook: Python triggers n8n workflows via HTTP POST
""",
    "ai_automation.txt": """
AI Automation with LLMs
========================
Large Language Models (LLMs) can dramatically improve automation.

Use Cases:
- Email classification and routing (urgent vs spam vs sales)
- Document summarization (PDFs, articles, reports)
- Data extraction from unstructured text
- Customer support automation
- Code generation and review

OpenAI API Basics:
- gpt-4o-mini: cheapest and fastest, good for most tasks
- gpt-4o: most capable, use for complex reasoning
- Use structured output (Pydantic) for reliable JSON extraction
- Function calling allows the AI to invoke your Python functions

RAG (Retrieval-Augmented Generation):
- Combine LLMs with your own documents
- Documents are split, embedded, and stored in a vector database
- At query time, retrieve relevant chunks and pass them to the LLM
- This prevents hallucination and keeps answers up-to-date
""",
}


# ── Main Demo ──────────────────────────────────────────────────────────────────

def main():
    print("🔍 RAG Pipeline Demo\n")

    # 1. Load documents
    print("1. Loading documents…")
    docs = load_from_strings(SAMPLE_DOCS)
    print(f"  Loaded {len(docs)} documents")

    # 2. Split into chunks
    print("\n2. Splitting into chunks…")
    chunks = split_documents(docs)

    # 3. Build vector store (use persist=False for demo to avoid disk writes)
    print("\n3. Building vector store…")
    vector_store = build_vector_store(chunks, persist=False)

    # 4. Build RAG chain
    print("\n4. Building RAG chain…")
    chain, retriever = build_rag_chain(vector_store)

    # 5. Ask questions
    print("\n5. Asking questions:\n")
    questions = [
        "How do I monitor a folder for new files in Python?",
        "What is the difference between n8n and Zapier?",
        "What is RAG and why is it useful?",
        "What model should I use for cheap tasks?",
    ]

    for q in questions:
        result = ask(chain, q, retriever)
        print(f"Q: {q}")
        print(f"A: {result['answer']}")
        print(f"Sources: {', '.join(result['sources'])}")
        print()


if __name__ == "__main__":
    main()
