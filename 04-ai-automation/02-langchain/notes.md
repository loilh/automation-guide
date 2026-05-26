# 🦜 LangChain — Agents, Memory, and RAG

> **Track:** AI Automation  
> **Difficulty:** Intermediate  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

Raw LLM APIs are stateless one-shot calls. Real automation needs:
- **Multi-step reasoning** — the AI decides which tool to call next based on results
- **Memory** — remember what was said earlier in the session
- **RAG (Retrieval-Augmented Generation)** — answer questions from YOUR documents, not just training data
- **Composable pipelines** — chain prompt → LLM → parser → tool → LLM in clean code

LangChain provides the primitives (Chains, Agents, Tools, Memory, Vector Stores) to build all of this.

---

## 📖 Theory / Purpose

```
┌─────────────────────────────────────────────────┐
│                LangChain Stack                   │
│                                                  │
│  [Your Data]──→ Embeddings ──→ Vector Store      │
│                                     │            │
│  User Query ──→ [Agent/Chain]       │            │
│                      │         Retriever         │
│                    LLM  ←──────────┘             │
│                      │                           │
│                   [Tools] ←─── Python functions  │
│                      │                           │
│                   Output                         │
└─────────────────────────────────────────────────┘
```

### Core Primitives

| Primitive | Purpose | Example |
|-----------|---------|---------|
| `ChatPromptTemplate` | Reusable prompt with variables | "Summarize {text} in {lang}" |
| `LLMChain` | Prompt → LLM → output | Simple Q&A |
| `SequentialChain` | Chain multiple LLMs | Extract → Translate → Summarize |
| `ReAct Agent` | LLM decides which tool to call | Web search agent |
| `ConversationMemory` | Store chat history | Customer support bot |
| `VectorStore` | Semantic search over documents | RAG pipeline |

---

## 🔑 Core Concepts

### 1. LCEL (LangChain Expression Language)
Modern LangChain uses the pipe `|` operator to compose chains:
```python
chain = prompt | llm | output_parser
result = chain.invoke({"input": "hello"})
```

### 2. ReAct Agent Loop
```
Thought: I need to find the current BTC price
Action: search_web("bitcoin price today")
Observation: BTC is $65,432
Thought: I have the answer
Final Answer: Bitcoin is currently $65,432
```
The agent repeats Thought → Action → Observation until it has enough to answer.

### 3. RAG Pipeline
```
[Documents] → [Split into chunks] → [Embed chunks] → [Store in VectorDB]
                                                            │
[User Question] → [Embed question] → [Similarity search] ──┘
                                            │
                                    [Top K chunks]
                                            │
                                 [LLM + context] → [Answer]
```

### 4. Memory Types
- `ConversationBufferMemory` — stores all messages (expensive for long convos)
- `ConversationBufferWindowMemory` — last N messages only
- `ConversationSummaryMemory` — summarizes old turns (best for long sessions)

---

## 💡 Examples

See `examples/langchain_agent.py` for a ReAct agent with custom tools.  
See `examples/rag_pipeline.py` for a full RAG pipeline over local documents.

---

## 🔗 What's Next

- [n8n AI Nodes](../03-n8n-ai-nodes/notes.md) — no-code AI agents
- [Local AI with Ollama](../04-local-ai-ollama/notes.md) — run models locally
