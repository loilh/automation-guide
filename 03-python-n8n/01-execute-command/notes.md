# Pattern 1: Execute Command Node

> **Track:** Python + n8n  
> **Difficulty:** Beginner  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

You have a Python script with complex logic (data processing, ML model, file manipulation) and want to trigger it from an n8n workflow — without building a full API server.

---

## 📖 How it Works

```
n8n Workflow
    │
[Schedule / Webhook / any trigger]
    │
[Execute Command Node]
    │  runs: python3 /scripts/process.py --input "{{ $json.url }}"
    │
[Parse output from stdout]
    │
[Next node — Slack, DB, Email...]
```

The **Execute Command** node runs a shell command on the server where n8n is hosted. Your Python script prints JSON to stdout → n8n reads it.

---

## 🔑 Rules for the Python Script

```python
# ✅ Output data as JSON to stdout
import json, sys
result = {"status": "ok", "count": 42}
print(json.dumps(result))  # n8n reads this

# ✅ Use sys.argv for input from n8n
url = sys.argv[1]  # passed from n8n: python3 script.py {{ $json.url }}

# ✅ Exit with code 0 on success, 1 on failure
sys.exit(0)

# ❌ Don't print debug logs to stdout — use stderr
import sys
print("debug info", file=sys.stderr)  # goes to logs, not n8n output
```

---

## ⚙️ n8n Node Config

```
Node: Execute Command
Command: python3 /scripts/process_data.py --input "{{ $json.data }}"

After execution:
  stdout → available as $json.stdout
  stderr → available as $json.stderr
  exitCode → $json.exitCode
```

Parse the JSON output in the next Code node:
```js
const result = JSON.parse($input.first().json.stdout);
return [{ json: result }];
```

---

## 🔗 What's Next

- [Python API as Node](../02-python-api-as-node/notes.md) — more robust pattern for production
