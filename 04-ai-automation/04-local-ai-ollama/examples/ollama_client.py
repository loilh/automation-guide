"""
ollama_client.py
────────────────
Use local AI models via Ollama — free, private, no API key needed.

Covers:
  - Basic chat (via httpx)
  - OpenAI-compatible SDK usage (drop-in replacement)
  - Streaming responses
  - Local embeddings for RAG
  - Batch processing (classify/summarize at zero cost)

Prerequisites:
    1. Install Ollama: https://ollama.com
    2. Pull a model: ollama pull llama3.2
    3. Optional embeddings: ollama pull nomic-embed-text
    pip install httpx openai python-dotenv
    python ollama_client.py
"""

import json
import httpx
import numpy as np
from typing import Iterator

OLLAMA_BASE = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"          # 3B params, ~2GB, good for most tasks
EMBED_MODEL = "nomic-embed-text"    # fast local embeddings


# ── 1. Check Ollama Status ─────────────────────────────────────────────────────

def is_ollama_running() -> bool:
    """Check if Ollama server is running."""
    try:
        resp = httpx.get(f"{OLLAMA_BASE}/api/tags", timeout=3)
        return resp.status_code == 200
    except Exception:
        return False


def list_models() -> list[str]:
    """List installed Ollama models."""
    resp = httpx.get(f"{OLLAMA_BASE}/api/tags")
    resp.raise_for_status()
    return [m["name"] for m in resp.json().get("models", [])]


# ── 2. Basic Chat (via httpx) ──────────────────────────────────────────────────

def chat(
    prompt: str,
    system: str = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.3,
) -> str:
    """One-shot chat completion using Ollama API directly."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = httpx.post(
        f"{OLLAMA_BASE}/api/chat",
        json={
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        },
        timeout=120,  # local models can be slow on first run
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"]


# ── 3. Streaming Response ─────────────────────────────────────────────────────

def stream_chat(prompt: str, model: str = DEFAULT_MODEL) -> Iterator[str]:
    """Stream response tokens as they're generated."""
    with httpx.stream(
        "POST",
        f"{OLLAMA_BASE}/api/chat",
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
        },
        timeout=120,
    ) as resp:
        for line in resp.iter_lines():
            if line:
                chunk = json.loads(line)
                if not chunk.get("done"):
                    yield chunk["message"]["content"]


# ── 4. OpenAI-Compatible Interface ────────────────────────────────────────────
# Drop-in replacement for OpenAI calls — just change base_url

def get_openai_compatible_client():
    """
    Returns an OpenAI client pointed at Ollama.
    Use exactly like the OpenAI SDK — just swap models.
    """
    from openai import OpenAI
    return OpenAI(
        base_url=f"{OLLAMA_BASE}/v1",
        api_key="ollama",  # required by SDK but ignored by Ollama
    )


def chat_openai_style(prompt: str, system: str = None, model: str = DEFAULT_MODEL) -> str:
    """Use the OpenAI SDK to call Ollama (compatible interface)."""
    client = get_openai_compatible_client()
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.3,
    )
    return resp.choices[0].message.content


# ── 5. Local Embeddings ────────────────────────────────────────────────────────

def embed(text: str, model: str = EMBED_MODEL) -> list[float]:
    """Get vector embedding for a text (for RAG, semantic search, etc.)."""
    resp = httpx.post(
        f"{OLLAMA_BASE}/api/embeddings",
        json={"model": model, "prompt": text},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def simple_rag(query: str, documents: list[str]) -> dict:
    """
    Minimal RAG: embed query + docs, find most similar, ask LLM.
    For production use LangChain + ChromaDB (see rag_pipeline.py).
    """
    print(f"  Embedding {len(documents)} documents…")
    doc_embeddings = [embed(doc) for doc in documents]
    query_embedding = embed(query)

    # Find top-2 most similar documents
    similarities = [cosine_similarity(query_embedding, de) for de in doc_embeddings]
    top_indices = sorted(range(len(similarities)), key=lambda i: similarities[i], reverse=True)[:2]
    context = "\n\n".join(documents[i] for i in top_indices)

    # Ask LLM with context
    answer = chat(
        prompt=f"Question: {query}",
        system=f"Answer based on this context only:\n\n{context}",
    )
    return {
        "answer": answer,
        "top_docs": [documents[i][:80] + "…" for i in top_indices],
        "similarities": [round(similarities[i], 3) for i in top_indices],
    }


# ── 6. Batch Processing ────────────────────────────────────────────────────────

def classify_texts(texts: list[str], categories: list[str]) -> list[dict]:
    """
    Classify a list of texts into categories using local AI.
    Zero API cost — ideal for large batches.
    """
    results = []
    cats = ", ".join(categories)

    for i, text in enumerate(texts):
        print(f"  Classifying {i+1}/{len(texts)}…", end="\r")
        label = chat(
            prompt=f'Classify this text into exactly one of these categories: {cats}\n\nText: "{text}"\n\nRespond with ONLY the category name, nothing else.',
            temperature=0,
        ).strip()

        # Normalize to closest valid category
        matched = next((c for c in categories if c.lower() in label.lower()), "unknown")
        results.append({"text": text[:60] + "…" if len(text) > 60 else text, "category": matched})

    print()
    return results


# ── Demo ──────────────────────────────────────────────────────────────────────

def main():
    print("🦙 Ollama Local AI Demo\n")

    # Check if Ollama is running
    if not is_ollama_running():
        print("⚠️  Ollama is not running!")
        print("   Start it with: ollama serve")
        print("   Then pull a model: ollama pull llama3.2")
        return

    models = list_models()
    print(f"✅ Ollama running. Installed models: {models}\n")

    if not models:
        print("No models installed. Run: ollama pull llama3.2")
        return

    model = DEFAULT_MODEL if DEFAULT_MODEL in models[0] else models[0]

    # 1. Basic chat
    print("1. Basic chat:")
    answer = chat(
        "What are 3 benefits of running AI locally instead of using an API? Be very brief.",
        system="Be concise. Max 3 bullet points.",
        model=model,
    )
    print(answer)

    # 2. Streaming
    print("\n2. Streaming response:")
    print("Generating: ", end="", flush=True)
    for token in stream_chat("Count from 1 to 5, one number per line.", model=model):
        print(token, end="", flush=True)
    print()

    # 3. OpenAI-compatible interface
    print("\n3. OpenAI-compatible interface:")
    answer = chat_openai_style(
        "What is the capital of Vietnam? One word answer.",
        model=model,
    )
    print(f"  Answer: {answer}")

    # 4. Embeddings + simple RAG (only if nomic-embed-text is installed)
    if any("nomic-embed-text" in m for m in models):
        print("\n4. Local RAG (embeddings + semantic search):")
        docs = [
            "Python's asyncio library enables concurrent I/O operations without threads.",
            "n8n is a workflow automation tool that connects apps and APIs visually.",
            "Docker containers package code and dependencies for consistent deployment.",
            "Redis is an in-memory data store used for caching and message queuing.",
        ]
        result = simple_rag("How do I run multiple tasks at the same time in Python?", docs)
        print(f"  Q: How do I run multiple tasks at the same time in Python?")
        print(f"  A: {result['answer'][:200]}…")
        print(f"  Top docs: {result['top_docs']}")
    else:
        print("\n4. (Skipping RAG — run 'ollama pull nomic-embed-text' to enable)")

    # 5. Batch classification (zero cost!)
    print("\n5. Batch text classification (free, no API):")
    emails = [
        "URGENT: Your account has been hacked! Click here now!",
        "Hi, I'd like to schedule a demo of your product next week.",
        "My order #12345 hasn't arrived after 2 weeks. Please help!",
        "Here's the Q3 report you asked for. Let me know if you have questions.",
    ]
    results = classify_texts(emails, ["spam", "sales", "support", "internal"])
    for r in results:
        print(f"  [{r['category'].upper():8}] {r['text']}")


if __name__ == "__main__":
    main()
