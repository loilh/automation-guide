# 🤖 Automation Guide — Zero to Hero

> Master automation with **Python + n8n + AI**. From simple scripts to production-grade AI-powered workflows.

---

## 🗺️ Learning Roadmap

```
Stage 1 ── Python Automation Basics       (scripts, scraping, APIs, scheduling)
Stage 2 ── n8n Workflows                  (no-code/low-code automation platform)
Stage 3 ── Python + n8n Integration       (best of both worlds)
Stage 4 ── AI Automation                  (OpenAI, LangChain, local AI)
Stage 5 ── Real-World Projects            (end-to-end, deployable automation)
```

---

## 📁 Repo Structure

Each topic has:
- `notes.md` — concept, theory, examples, real-world use cases
- `examples/` — runnable Python scripts (`.py`)
- `workflows/` — importable n8n workflows (`.json`)

```
automation-guide/
├── 01-python-automation/     Python scripts for every automation need
├── 02-n8n/                   n8n workflows from zero to advanced
├── 03-python-n8n/            Bridge: call Python from n8n and vice versa
├── 04-ai-automation/         OpenAI · LangChain · n8n AI nodes · Ollama
└── 05-projects/              5 complete end-to-end automation projects
```

---

## 📑 Track 01 · Python Automation

| # | Topic | Scripts |
|---|---|---|
| [01](./01-python-automation/01-file-and-os/notes.md) | File & OS Automation | file_organizer.py, bulk_rename.py, folder_watcher.py |
| [02](./01-python-automation/02-web-scraping/notes.md) | Web Scraping | basic_scraper.py, async_scraper.py, scrape_to_csv.py |
| [03](./01-python-automation/03-apis-and-http/notes.md) | APIs & HTTP | api_client.py, webhook_server.py, retry_client.py |
| [04](./01-python-automation/04-scheduling/notes.md) | Scheduling | apscheduler_example.py, celery_task.py |
| [05](./01-python-automation/05-notifications/notes.md) | Notifications | send_email.py, slack_notify.py, telegram_bot.py |
| [06](./01-python-automation/06-browser-automation/notes.md) | Browser Automation | playwright_scrape.py, fill_form.py, screenshot.py |

---

## 📑 Track 02 · n8n

| # | Topic | Workflows |
|---|---|---|
| [01](./02-n8n/01-getting-started/notes.md) | Getting Started | docker-compose.yml, hello-world.json |
| [02](./02-n8n/02-core-nodes/notes.md) | Core Nodes | core-nodes-demo.json |
| [03](./02-n8n/03-http-webhooks/notes.md) | HTTP & Webhooks | http-request.json, webhook-trigger.json |
| [04](./02-n8n/04-data-transformation/notes.md) | Data Transformation | data-transform.json |
| [05](./02-n8n/05-integrations/notes.md) | Integrations (Slack, Sheets, Notion) | slack-alert.json, sheets-sync.json |
| [06](./02-n8n/06-error-handling/notes.md) | Error Handling & Retries | error-workflow.json |

---

## 📑 Track 03 · Python + n8n Integration

| # | Pattern | What You Build |
|---|---|---|
| [01](./03-python-n8n/01-execute-command/notes.md) | Execute Command Node | Call any Python script from n8n |
| [02](./03-python-n8n/02-python-api-as-node/notes.md) | Python FastAPI as n8n Node | Build a REST API, call it from n8n |
| [03](./03-python-n8n/03-trigger-from-python/notes.md) | Trigger n8n from Python | Python event → n8n workflow via webhook |

---

## 📑 Track 04 · AI Automation

| # | Topic | What You Build |
|---|---|---|
| [01](./04-ai-automation/01-openai-basics/notes.md) | OpenAI API | GPT summarizer, structured output, function calling |
| [02](./04-ai-automation/02-langchain/notes.md) | LangChain | AI agent, RAG pipeline, tool use |
| [03](./04-ai-automation/03-n8n-ai-nodes/notes.md) | n8n AI Nodes | AI Agent workflow, RAG with vector store |
| [04](./04-ai-automation/04-local-ai-ollama/notes.md) | Local AI (Ollama) | Run LLMs locally, no API cost |

---

## 📑 Track 05 · Real-World Projects

| # | Project | Stack |
|---|---|---|
| [01](./05-projects/01-price-monitor/) | Price Monitor & Alert | Python + BeautifulSoup + n8n + Telegram |
| [02](./05-projects/02-auto-report/) | Auto Report Generator | Python + Pandas + n8n + Email |
| [03](./05-projects/03-ai-email-assistant/) | AI Email Assistant | Python + OpenAI + n8n + Gmail |
| [04](./05-projects/04-slack-bot/) | Slack Automation Bot | Python + Slack SDK + n8n |
| [05](./05-projects/05-web-scraper-pipeline/) | Web Scraper Pipeline | Python + Playwright + n8n + Google Sheets |

---

## ⚡ Quick Start

```bash
# Clone this repo
git clone git@github.com:loilh/automation-guide.git
cd automation-guide

# Set up Python environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run n8n locally
cd 02-n8n/01-getting-started
docker-compose up -d
# Open http://localhost:5678
```

---

## 📚 Core Resources

- 🌐 [n8n documentation](https://docs.n8n.io)
- 🌐 [n8n community workflows](https://n8n.io/workflows)
- 📖 *Automate the Boring Stuff with Python* — Al Sweigart (free: automatetheboringstuff.com)
- 🎥 [NetworkChuck — n8n tutorials](https://www.youtube.com/@NetworkChuck)
- 🎥 [Dave Ebbelaar — LangChain & AI automation](https://www.youtube.com/@daveebbelaar)
- 🌐 [LangChain docs](https://python.langchain.com)
- 🌐 [OpenAI API docs](https://platform.openai.com/docs)
