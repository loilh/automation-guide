# ⚙️ 02 · n8n Workflows

> n8n is a **self-hostable workflow automation tool** — like Zapier but open source, programmable, and free to self-host. Connect 400+ apps, write custom JS/Python logic, and run everything on your own server.

## Why n8n?

| | n8n | Zapier | Make (Integromat) |
|---|---|---|---|
| **Self-host** | ✅ Free | ❌ | ❌ |
| **Code nodes** | ✅ JS + Python | Limited | Limited |
| **Pricing** | Free (self-host) | $$$$ | $$ |
| **AI nodes** | ✅ Built-in | ❌ | ❌ |
| **Open source** | ✅ | ❌ | ❌ |

## Topics

| # | Topic | What you build |
|---|---|---|
| [01](./01-getting-started/notes.md) | Getting Started | Install n8n via Docker, first workflow |
| [02](./02-core-nodes/notes.md) | Core Nodes | Trigger, Set, IF, Switch, Loop, Merge |
| [03](./03-http-webhooks/notes.md) | HTTP & Webhooks | Call any API, receive webhooks |
| [04](./04-data-transformation/notes.md) | Data Transformation | Filter, map, aggregate JSON |
| [05](./05-integrations/notes.md) | Integrations | Slack, Google Sheets, Notion, Gmail |
| [06](./06-error-handling/notes.md) | Error Handling | Retry, fallback, alert on failure |

## Importing Workflows

Every `workflows/` folder has `.json` files you can import directly into n8n:

```
n8n UI → top-right menu → Import from File → select .json
```

## Quick Start

```bash
# Run n8n with Docker
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Or use docker-compose (recommended)
cd 01-getting-started
docker-compose up -d

# Open n8n
open http://localhost:5678
```
