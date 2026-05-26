# 🔗 03 · Python + n8n Integration

> The best of both worlds: n8n's visual workflow builder + Python's full power.

## Three Integration Patterns

| Pattern | When to use | Latency |
|---|---|---|
| [01 Execute Command](./01-execute-command/notes.md) | n8n runs a Python script on the same server | Low |
| [02 Python API as Node](./02-python-api-as-node/notes.md) | Python exposes a FastAPI endpoint, n8n calls it | Low-Medium |
| [03 Trigger n8n from Python](./03-trigger-from-python/notes.md) | Python event fires → n8n webhook starts workflow | Low |

## Architecture Decision

```
Simple script, same server?         → Execute Command Node
Complex logic, reusable service?    → FastAPI + HTTP Request Node
Python detects event, n8n reacts?   → Webhook trigger from Python
```
