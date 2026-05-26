# 🤖 04 · AI Automation

> Add intelligence to your automations — summarize, classify, extract, generate, and reason using LLMs.

## Topics

| # | Topic | What you build |
|---|---|---|
| [01](./01-openai-basics/notes.md) | OpenAI API | Chat, structured output, function calling, vision |
| [02](./02-langchain/notes.md) | LangChain | AI agents, RAG pipeline, memory, tools |
| [03](./03-n8n-ai-nodes/notes.md) | n8n AI Nodes | AI Agent, Chat, vector store — no code needed |
| [04](./04-local-ai-ollama/notes.md) | Local AI (Ollama) | Run Llama, Mistral, Gemma locally — free, private |

## Quick Start

```bash
# OpenAI
pip install openai python-dotenv
# .env: OPENAI_API_KEY=sk-...

# LangChain
pip install langchain langchain-openai langchain-community chromadb

# Ollama (local AI)
brew install ollama        # macOS
ollama pull llama3.2       # download model (~2GB)
ollama run llama3.2        # chat in terminal
```

## AI in n8n

n8n has built-in AI nodes (no code needed):
- **AI Agent** — autonomous agent with tools
- **OpenAI** — direct GPT calls
- **Ollama** — local AI models
- **Vector Store** — embed + retrieve docs
- **Chat Memory** — persist conversation history
