# n8n — Getting Started

> **Track:** n8n  
> **Difficulty:** Beginner  
> **Time:** ~1 hour  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

Building integrations between apps normally requires code for every connection:
- Write a script → call API A → transform data → call API B → handle errors → schedule it → host it
- Every integration is a separate project with dependencies, deployment, monitoring

n8n gives you a visual canvas to connect apps with drag-and-drop nodes — and drops into code when you need it.

---

## 📖 Theory: How n8n Works

```
Trigger Node          Process Nodes               Output Node
     │                     │   │   │                   │
[New email]  →→→  [Extract data] → [Transform] → [Save to Sheet]
     │                                                  │
  Starts the                                     Final destination
  workflow
```

**Key concepts:**
- **Workflow** = a connected graph of nodes
- **Node** = one step (trigger, action, transformation)
- **Execution** = one run of the workflow
- **Credentials** = stored API keys / OAuth tokens (never hardcoded)
- **Expression** = `{{ $json.fieldName }}` — reference data from previous nodes

---

## 🔑 Core Concepts

| Term | What it means |
|---|---|
| **Trigger node** | Starts the workflow (webhook, schedule, email, etc.) |
| **Action node** | Does something (send Slack, update DB, call API) |
| `$json` | The output data of the previous node |
| `$items` | All items from the previous node |
| `$node["NodeName"].json` | Reference a specific earlier node's output |
| **Item** | One record of data flowing through the workflow |
| **Binary data** | Files (images, PDFs) passed between nodes |

---

## 💡 n8n Expressions Cheatsheet

```js
// Access previous node output
{{ $json.email }}
{{ $json["first name"] }}        // keys with spaces

// String operations
{{ $json.name.toUpperCase() }}
{{ $json.price.toFixed(2) }}

// Date/time
{{ $now.toISO() }}               // current time ISO string
{{ $today.format("YYYY-MM-DD") }}

// Conditionals
{{ $json.status === "active" ? "✅" : "❌" }}

// Reference specific node
{{ $node["HTTP Request"].json.data.items }}

// Previous node's item count
{{ $items().length }}
```

---

## ⚙️ Docker Setup

> See `docker-compose.yml` in this folder.

```bash
# Start n8n
docker-compose up -d

# View logs
docker-compose logs -f n8n

# Stop
docker-compose down

# Update n8n
docker-compose pull && docker-compose up -d
```

**n8n opens at:** http://localhost:5678

**Data persists in:** `~/.n8n/` (mapped via Docker volume)

---

## 🌍 n8n Hosting Options

| Option | Cost | Best for |
|---|---|---|
| **Docker (local)** | Free | Development, learning |
| **n8n Cloud** | $20/month | No-maintenance production |
| **VPS (DigitalOcean, Hetzner)** | $5-10/month | Self-hosted production |
| **Railway / Render** | Free tier | Small workflows |

---

## 🔗 What's Next

- [Core Nodes](../02-core-nodes/notes.md) — learn the essential building blocks
- [HTTP & Webhooks](../03-http-webhooks/notes.md) — connect to any API
