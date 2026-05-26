"""
basic_scraper.py
────────────────
Scrape a webpage and extract structured data using requests + BeautifulSoup.
Uses Hacker News as a live, scraping-friendly example.

Usage:
    pip install requests beautifulsoup4
    python basic_scraper.py
    python basic_scraper.py --url https://example.com --selector "h1"
"""

import sys
import time
import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass, asdict
import json

# ── Config ────────────────────────────────────────────────────────────────────
DEFAULT_URL = "https://news.ycombinator.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

@dataclass
class Story:
    rank: int
    title: str
    url: str
    points: int
    comments: int

# ── Scraper ───────────────────────────────────────────────────────────────────
def fetch_page(url: str, retries: int = 3) -> str:
    """Fetch page HTML with retry logic."""
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            print(f"  Attempt {attempt}/{retries} failed: {e}")
            if attempt < retries:
                time.sleep(2 ** attempt)  # exponential backoff
    raise RuntimeError(f"Failed to fetch {url} after {retries} attempts")


def parse_hn(html: str) -> list[Story]:
    """Parse Hacker News front page into Story objects."""
    soup = BeautifulSoup(html, "html.parser")
    stories = []

    # Each story is in a <tr class="athing">
    for row in soup.select("tr.athing"):
        rank_el   = row.select_one(".rank")
        title_el  = row.select_one(".titleline > a")
        if not rank_el or not title_el:
            continue

        # Metadata (points, comments) is in the NEXT sibling <tr>
        meta_row  = row.find_next_sibling("tr")
        score_el  = meta_row.select_one(".score") if meta_row else None
        cmt_links = meta_row.select("a") if meta_row else []

        points   = int(score_el.text.split()[0]) if score_el else 0
        # Last <a> in meta row is usually the comments link
        comments = 0
        if cmt_links:
            last = cmt_links[-1].text
            if "comment" in last:
                comments = int(last.split()[0].replace(",", ""))

        stories.append(Story(
            rank     = int(rank_el.text.strip(".")),
            title    = title_el.text.strip(),
            url      = title_el.get("href", ""),
            points   = points,
            comments = comments,
        ))

    return stories


def scrape_hn(pages: int = 1) -> list[Story]:
    """Scrape one or more pages of Hacker News."""
    all_stories = []
    for page in range(1, pages + 1):
        url = DEFAULT_URL if page == 1 else f"{DEFAULT_URL}?p={page}"
        print(f"Fetching page {page}…")
        html = fetch_page(url)
        stories = parse_hn(html)
        all_stories.extend(stories)
        if page < pages:
            time.sleep(2)  # polite delay between pages
    return all_stories


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("🔍 Scraping Hacker News…\n")
    stories = scrape_hn(pages=1)

    # Print top 10
    print(f"{'#':>3}  {'Points':>6}  {'Cmts':>5}  Title")
    print("─" * 70)
    for s in stories[:10]:
        title = s.title[:55] + "…" if len(s.title) > 55 else s.title
        print(f"{s.rank:>3}  {s.points:>6}  {s.comments:>5}  {title}")

    # Save all to JSON
    output = "hn_stories.json"
    with open(output, "w") as f:
        json.dump([asdict(s) for s in stories], f, indent=2)
    print(f"\n✓ Saved {len(stories)} stories → {output}")


if __name__ == "__main__":
    main()
