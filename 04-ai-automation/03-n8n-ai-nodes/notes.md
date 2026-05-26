# 🤖 n8n AI Nodes — No-Code AI Agents

> **Track:** AI Automation  
> **Difficulty:** Beginner  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

You want AI in your automations but don't want to write Python code for every workflow.
n8n's built-in AI nodes let you add GPT, vector search, and memory to any workflow
by dragging and dropping — no code required.

---

## 📖 Theory / Purpose

n8n has a dedicated "AI" node category with:

| Node | What it Does |
|------|-------------|
| **AI Agent** | Autonomous agent — decides which tools to call |
| **OpenAI** | Direct GPT calls (chat, image, audio, embedding) |
| **Ollama** | Local AI models (no API key needed) |
| **Chat Memory** | Persist conversation history across sessions |
| **Vector Store** | Store and retrieve documents by semantic similarity |
| **Embeddings** | Convert text to vectors (OpenAI, Ollama) |
| **Text Splitter** | Chunk documents for RAG |
| **Document Loader** | Load PDFs, URLs, Google Drive files |
| **Output Parser** | Force structured JSON from LLM output |

---

## 🔑 Core Concepts

### AI Agent Node
The most powerful node. It's a full ReAct agent loop:
```
User Message
    │
  Agent (LLM)
    │
  ┌─┴──────────────────────────┐
  │ Tool: HTTP Request          │  ← calls external APIs
  │ Tool: Code                  │  ← runs JavaScript
  │ Tool: Search                │  ← web search (with plugin)
  │ Tool: Vector Store Retrieval│  ← searches your docs
  └────────────────────────────┘
    │
  Final Answer
```

**Key settings:**
- **Chat Model**: OpenAI, Anthropic, Ollama, etc.
- **Memory**: enable to remember previous messages
- **Tools**: attach any n8n node as a callable tool

### Chat Memory Types
- **Window Buffer Memory** — last N messages (default, good for most cases)
- **Token Buffer Memory** — last N tokens (respects model context limit)
- **Summary Memory** — Summarizes old messages (best for long conversations)

### RAG in n8n (No-Code)
```
[PDF / URL / Google Drive]
         │
    [Document Loader]
         │
    [Text Splitter]  ← chunk size: 500, overlap: 50
         │
    [Embeddings]     ← OpenAI text-embedding-3-small
         │
    [Vector Store]   ← Pinecone / Qdrant / in-memory
         │
    [Retrieval Tool] ← attached to AI Agent
```

---

## ⚙️ n8n Node Configs

### OpenAI Node (direct call)
```
Node: OpenAI
Resource: Text
Operation: Message a Model
Model: gpt-4o-mini
Messages:
  - System: You are a helpful assistant
  - User: {{ $json.user_input }}
Options:
  - Temperature: 0.3
  - Max Tokens: 500
```

### AI Agent Node
```
Node: AI Agent
Chat Model: OpenAI Chat Model
  └── Model: gpt-4o-mini
Memory: Window Buffer Memory
  └── Context Window Length: 5
Tools:
  └── HTTP Request Tool (call external API)
  └── Vector Store Retrieval (search your docs)
System Message: You are a customer support agent...
```

### Vector Store Setup (in-memory for testing)
```
1. HTTP Request → fetch document URL
2. Document Loader (from URL)
3. Text Splitter (chunk size: 500)
4. Embeddings (OpenAI)
5. In-Memory Vector Store (insert)

For queries:
6. AI Agent → Vector Store Retrieval tool
```

---

## 🔗 Real-World Use Cases

### Customer Support Bot
```
Webhook (chat message)
    │
AI Agent
    ├── Tool: Vector Store (your FAQ docs)
    ├── Tool: HTTP Request (check order status API)
    └── Memory: Window Buffer
    │
Respond to Webhook
```

### Email Auto-Classifier
```
Gmail Trigger (new email)
    │
OpenAI Node
  └── Classify: urgent / sales / spam / support
    │
Switch Node
  ├── urgent → Slack alert
  ├── sales → Pipedrive CRM
  └── spam → archive
```

### Document Q&A Pipeline
```
Schedule (daily)
    │
HTTP → fetch new PDFs
    │
Document Loader → Text Splitter → Embeddings → Pinecone
    │
(later) Webhook → AI Agent with Pinecone retrieval → Answer
```

---

## 💡 Tips

- Use **"Chat Trigger"** node to create a full chat UI in n8n automatically
- The **"Information Extractor"** node (wrapper around OpenAI) outputs structured JSON with zero config
- Connect any n8n node as a tool to the AI Agent — this makes every n8n integration (Slack, email, DB) callable by the AI
- Always set a **system message** that constrains the agent's behavior and persona

---

## 🔗 What's Next

- [Local AI with Ollama](../04-local-ai-ollama/notes.md) — run models without API costs
- [Real-World Projects](../../05-projects/README.md) — put it all together
