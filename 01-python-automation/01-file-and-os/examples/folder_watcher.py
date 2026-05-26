"""
folder_watcher.py
─────────────────
Watches a folder for new files and automatically processes them.
Uses the `watchdog` library for real-time file system events.

Usage:
    pip install watchdog
    python folder_watcher.py                     # watches ~/Downloads
    python folder_watcher.py /path/to/watch      # watches specific folder

What it does:
    - Detects new files dropped into the watched folder
    - Runs a processing function on each new file
    - Customize process_file() for your use case
"""

import sys
import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Customize this function ────────────────────────────────────────────────────
def process_file(path: Path):
    """
    Called whenever a new file appears in the watched folder.
    Replace with your own logic:
      - Parse a CSV → insert to database
      - Convert image format
      - Send file contents to an API
      - Move to another folder based on content
    """
    log.info(f"📄 New file: {path.name}  ({path.stat().st_size:,} bytes)")

    # Example: log to a file
    log_file = path.parent / "processed.log"
    with log_file.open("a") as f:
        f.write(f"{path.name}\n")

    # Example: move PDFs to a specific folder
    if path.suffix.lower() == ".pdf":
        dest = path.parent / "PDFs" / path.name
        dest.parent.mkdir(exist_ok=True)
        path.rename(dest)
        log.info(f"  → Moved to PDFs/{path.name}")

# ── Watchdog event handler ─────────────────────────────────────────────────────
class NewFileHandler(FileSystemEventHandler):
    def __init__(self, cooldown: float = 1.0):
        """
        cooldown: seconds to wait after file creation before processing
                  (gives time for the file to finish writing)
        """
        self.cooldown = cooldown
        self._recently_processed = set()

    def on_created(self, event):
        if event.is_directory:
            return

        path = Path(event.src_path)

        # Skip hidden files and temp files
        if path.name.startswith(".") or path.suffix in {".tmp", ".crdownload", ".part"}:
            return

        # Avoid double-processing (some apps trigger multiple events)
        if str(path) in self._recently_processed:
            return
        self._recently_processed.add(str(path))

        # Wait for file to finish writing
        time.sleep(self.cooldown)

        # Make sure file still exists (might have been moved)
        if path.exists():
            try:
                process_file(path)
            except Exception as e:
                log.error(f"Error processing {path.name}: {e}")

# ── Main ──────────────────────────────────────────────────────────────────────
def watch_folder(folder: Path):
    if not folder.exists():
        log.error(f"Folder not found: {folder}")
        sys.exit(1)

    log.info(f"👁️  Watching: {folder}")
    log.info("Press Ctrl+C to stop\n")

    event_handler = NewFileHandler(cooldown=1.5)
    observer = Observer()
    observer.schedule(event_handler, str(folder), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Stopping watcher...")
        observer.stop()

    observer.join()

if __name__ == "__main__":
    folder = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "Downloads"
    watch_folder(folder)
