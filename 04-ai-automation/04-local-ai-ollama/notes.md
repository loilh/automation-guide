# 🦙 Local AI with Ollama — Free, Private, No API Key

> **Track:** AI Automation  
> **Difficulty:** Beginner  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

OpenAI API costs money and sends your data to the cloud.
For sensitive data, high-volume processing, or offline use, you want AI running **on your own machine** — free and private.

Ollama makes this simple: one command to install, one command to pull a model.

---

## 📖 Theory / Purpose

```
┌─────────────────────────────────────────────┐
│              Your Machine                    │
│                                              │
│  ollama serve (port 11434)                  │
│       │                                      │
│  ┌────┴──────────────────────┐               │
│  │  Llama 3.2 (3B params)   │  ← free       │
│  │  Mistral 7B               │  ← free       │
│  │  Gemma 3 (4B)             │  ← free       │
│  │  CodeLlama                │  ← free       │
│  └───────────────────────────┘               │
│       │                                      │
│  HTTP API (OpenAI-compatible)                │
│  http://localhost:11434                      │
└─────────────────────────────────────────────┘
       │
  Python (httpx / openai SDK)
  n8n (Ollama node)
```

Ollama exposes an **OpenAI-compatible REST API**, so you can swap OpenAI for Ollama with one line change.

---

## 🔑 Core Concepts

### Model Sizes vs Hardware

| Model | Size | RAM Needed | Best For |
|-------|------|-----------|---------|
| `llama3.2:1b` | ~0.7 GB | 4 GB | Quick tasks, fast |
| `llama3.2:3b` | ~2 GB | 8 GB | General tasks ✅ |
| `mistral:7b` | ~4 GB | 8 GB | Better quality |
| `llama3.1:8b` | ~5 GB | 16 GB | Best open model |
| `codellama:7b` | ~4 GB | 8 GB | Code generation |
| `nomic-embed-text` | ~0.3 GB | 4 GB | Embeddings / RAG |

### Key CLI Commands
```bash
ollama pull llama3.2         # download model
ollama run llama3.2          # chat in terminal
ollama list                  # see installed models
ollama serve                 # start API server (auto-starts on boot)
ollama ps                    # see running models
```

### API Endpoints
```
POST http://localhost:11434/api/chat       # chat completion
POST http://localhost:11434/api/generate   # text generation
POST http://localhost:11434/api/embeddings # get embeddings
GET  http://localhost:11434/api/tags       # list models
```

### OpenAI-Compatible Endpoint
```python
# Works with the OpenAI Python SDK!
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # required but ignored
)
```

---

## 💡 Installation

```bash
# macOS
brew install ollama
# or: curl -fsSL https://ollama.com/install.sh | sh

# Linux
curl -fsSL https://ollama.com/install.sh | sh

# Start server (runs automatically after install)
ollama serve

# Pull a model
ollama pull llama3.2      # ~2GB download
ollama pull nomic-embed-text   # for RAG embeddings
```

---

## 🔗 n8n Integration

In n8n, use the **Ollama** node or set the **base URL** in OpenAI credentials:

```
Ollama Chat Model node:
  Base URL: http://localhost:11434
  Model: llama3.2

# Or use Ollama node directly:
Node: Ollama
Model: llama3.2:3b
Prompt: {{ $json.user_input }}
```

**Note:** When n8n runs in Docker, use `http://host.docker.internal:11434` instead of `localhost`.

---

## 🔗 Real-World Use Cases

- **Private document Q&A** — RAG over confidential company docs, no data leaves your machine
- **Local code review** — CodeLlama reviews PRs without sending code to OpenAI
- **Batch processing** — classify/summarize thousands of items at zero API cost
- **Offline automation** — runs without internet, great for air-gapped environments

---

## 🔗 What's Next

- [Real-World Projects](../../05-projects/README.md) — apply everything you've learned
