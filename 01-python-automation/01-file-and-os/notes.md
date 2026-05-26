# File & OS Automation

> **Track:** Python Automation  
> **Difficulty:** Beginner  
> **Time:** ~2 hours  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

Without automation:
- Downloads folder has 500 mixed files — you sort them manually every week (20 min)
- Renaming 200 product images for a client takes an afternoon
- You forget to back up project folders before a deadline

With Python `pathlib` + `shutil` + `watchdog`: all of this runs automatically in the background.

---

## 📖 Theory & Purpose

Python's standard library has everything needed for file automation:

| Module | Purpose |
|---|---|
| `pathlib` | Modern, OOP path handling (`Path` objects) |
| `shutil` | Copy, move, delete files and folders |
| `os` | OS-level operations (env vars, process, low-level paths) |
| `watchdog` | Watch a folder for changes in real time |
| `glob` | Pattern matching for files |

**Key principle:** Always use `pathlib.Path` over string paths — cross-platform, readable, chainable.

---

## 🔑 Key Concepts

| Term | What it means |
|---|---|
| `Path` object | `Path("/home/loi/docs/file.txt")` — acts like a smart string |
| `path.glob("*.pdf")` | Find all PDFs in a folder |
| `path.rglob("*.py")` | Recursive glob — search all sub-folders |
| `shutil.move(src, dst)` | Move file (also works as rename) |
| `shutil.copy2(src, dst)` | Copy, preserving metadata |
| `watchdog.Observer` | Background thread that fires events on file changes |

---

## 💡 Examples

> 📄 See working scripts in `examples/`

### Basic Path Operations

```python
from pathlib import Path

# Current directory
cwd = Path.cwd()

# Home directory
home = Path.home()

# Build paths safely (cross-platform)
downloads = Path.home() / "Downloads"
report = downloads / "reports" / "q1.pdf"

# Check existence
print(report.exists())      # True/False
print(report.suffix)        # '.pdf'
print(report.stem)          # 'q1'
print(report.parent)        # ~/Downloads/reports

# Create directories
(Path.home() / "output" / "images").mkdir(parents=True, exist_ok=True)

# List all Python files recursively
for f in Path(".").rglob("*.py"):
    print(f)
```

### Read & Write Files

```python
from pathlib import Path

p = Path("notes.txt")

# Write
p.write_text("Hello, automation!\n", encoding="utf-8")

# Append
with p.open("a") as f:
    f.write("Second line\n")

# Read
content = p.read_text(encoding="utf-8")

# Read lines
lines = p.read_text().splitlines()
```

---

## ⚙️ Scripts in `examples/`

| Script | What it does |
|---|---|
| `file_organizer.py` | Sorts Downloads folder by file type into subfolders |
| `bulk_rename.py` | Batch renames files with prefix/suffix/pattern |
| `folder_watcher.py` | Watches a folder and auto-processes new files |
| `backup.py` | Zips and timestamps a folder backup |

---

## 🌍 Real-World Use Cases

| Use Case | Script pattern |
|---|---|
| Auto-sort Downloads daily | Organizer + cron/scheduler |
| Rename exported reports `report_2026-05-26.pdf` | bulk_rename with date |
| Auto-process uploaded invoices | folder_watcher triggers parser |
| Nightly backup of project folder | backup.py via scheduler |

---

## ⚠️ Common Mistakes

- Using `os.path.join()` instead of `Path /` operator — use `pathlib` instead
- Forgetting `exist_ok=True` in `mkdir()` — crashes if folder already exists
- Deleting files with `os.remove()` — no undo! Use `send2trash` for safe delete
- Not handling `PermissionError` when files are open in another app

---

## 🔗 What's Next

- [Web Scraping](../02-web-scraping/notes.md) — automate data collection from websites
- [Scheduling](../04-scheduling/notes.md) — run file automation on a schedule
