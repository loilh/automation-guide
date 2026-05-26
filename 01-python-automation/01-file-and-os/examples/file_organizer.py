"""
file_organizer.py
─────────────────
Automatically organizes a folder (e.g. Downloads) by sorting files
into subfolders based on their extension.

Usage:
    python file_organizer.py                    # organizes ~/Downloads
    python file_organizer.py /path/to/folder    # organizes a specific folder

Structure created:
    Downloads/
    ├── Images/      (.jpg, .png, .gif, .webp, .svg)
    ├── Documents/   (.pdf, .docx, .xlsx, .txt, .md)
    ├── Videos/      (.mp4, .mov, .avi, .mkv)
    ├── Audio/       (.mp3, .wav, .flac, .m4a)
    ├── Archives/    (.zip, .tar, .gz, .rar)
    ├── Code/        (.py, .js, .ts, .json, .yaml)
    └── Other/       (everything else)
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# ── Configuration ────────────────────────────────────────────────────────────
EXTENSION_MAP = {
    "Images":    {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".bmp", ".tiff"},
    "Documents": {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".txt", ".md", ".csv"},
    "Videos":    {".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"},
    "Audio":     {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"},
    "Archives":  {".zip", ".tar", ".gz", ".bz2", ".rar", ".7z"},
    "Code":      {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sh", ".sql"},
}

def get_category(suffix: str) -> str:
    """Return the category folder name for a file extension."""
    suffix = suffix.lower()
    for category, extensions in EXTENSION_MAP.items():
        if suffix in extensions:
            return category
    return "Other"

def organize_folder(target: Path, dry_run: bool = False) -> dict:
    """
    Organize all files in `target` into category subfolders.

    Args:
        target:  The folder to organize
        dry_run: If True, print actions without moving files

    Returns:
        Summary dict: {category: count_of_files_moved}
    """
    if not target.exists():
        raise FileNotFoundError(f"Folder not found: {target}")

    summary = {}
    skipped = []

    for file in target.iterdir():
        # Skip folders, hidden files, and this script itself
        if file.is_dir() or file.name.startswith("."):
            continue

        category = get_category(file.suffix)
        dest_dir = target / category

        # Handle filename conflicts
        dest_file = dest_dir / file.name
        if dest_file.exists():
            stem = file.stem
            suffix = file.suffix
            timestamp = datetime.now().strftime("%H%M%S")
            dest_file = dest_dir / f"{stem}_{timestamp}{suffix}"

        if dry_run:
            print(f"  [DRY RUN] {file.name} → {category}/")
        else:
            dest_dir.mkdir(exist_ok=True)
            shutil.move(str(file), str(dest_file))
            print(f"  ✓ {file.name} → {category}/")

        summary[category] = summary.get(category, 0) + 1

    return summary

def main():
    # Get target folder from CLI arg or default to Downloads
    if len(sys.argv) > 1:
        target = Path(sys.argv[1]).expanduser().resolve()
    else:
        target = Path.home() / "Downloads"

    dry_run = "--dry-run" in sys.argv

    print(f"\n🗂️  Organizing: {target}")
    print(f"{'[DRY RUN MODE]' if dry_run else ''}\n")

    try:
        summary = organize_folder(target, dry_run=dry_run)
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    print(f"\n{'─' * 40}")
    print("📊 Summary:")
    for category, count in sorted(summary.items()):
        print(f"   {category:<12} {count} file(s)")
    print(f"   {'Total':<12} {sum(summary.values())} file(s)")
    print(f"{'─' * 40}\n")

if __name__ == "__main__":
    main()
