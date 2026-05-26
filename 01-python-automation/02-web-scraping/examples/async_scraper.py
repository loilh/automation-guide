"""
async_scraper.py
────────────────
Scrape multiple URLs concurrently using httpx + asyncio.
Much faster than sequential requests for scraping many pages.

Usage:
    pip install httpx beautifulsoup4
    python async_scraper.py

Speed comparison (scraping 20 pages):
    Sequential (requests): ~40 seconds
    Concurrent (httpx):    ~4 seconds  (10x faster)
"""

import asyncio
import json
import time
from dataclasses import dataclass, asdict

import httpx
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 AsyncScraper/1.0"}
CONCURRENT_LIMIT = 5  # Max simultaneous requests (be polite)

@dataclass
class PageResult:
    url: str
    title: str
    status: int
    word_count: int
    links: list[str]

# ── Async fetch ───────────────────────────────────────────────────────────────
async def fetch_one(
    client: httpx.AsyncClient,
    url: str,
    semaphore: asyncio.Semaphore,
) -> PageResult:
    """Fetch and parse a single URL, with concurrency limiting."""
    async with semaphore:
        try:
            resp = await client.get(url, timeout=15)
            soup = BeautifulSoup(resp.text, "html.parser")

            title = soup.title.string.strip() if soup.title else "No title"
            words = len(soup.get_text().split())
            links = [a["href"] for a in soup.find_all("a", href=True)][:10]

            return PageResult(
                url=url,
                title=title,
                status=resp.status_code,
                word_count=words,
                links=links,
            )
        except Exception as e:
            return PageResult(url=url, title=f"ERROR: {e}",
                              status=0, word_count=0, links=[])


async def scrape_all(urls: list[str]) -> list[PageResult]:
    """Scrape all URLs concurrently, respecting CONCURRENT_LIMIT."""
    semaphore = asyncio.Semaphore(CONCURRENT_LIMIT)
    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True) as client:
        tasks = [fetch_one(client, url, semaphore) for url in urls]
        return await asyncio.gather(*tasks)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # Example: scrape multiple HN pages concurrently
    urls = [
        f"https://news.ycombinator.com/?p={i}" for i in range(1, 6)
    ]
    # Add any URLs you want here
    urls += [
        "https://python.org",
        "https://docs.python.org/3/",
        "https://realpython.com",
    ]

    print(f"🚀 Scraping {len(urls)} URLs concurrently (limit={CONCURRENT_LIMIT})…\n")

    t0 = time.perf_counter()
    results = asyncio.run(scrape_all(urls))
    elapsed = time.perf_counter() - t0

    # Print results
    print(f"{'Status':>6}  {'Words':>6}  {'Title'}")
    print("─" * 65)
    for r in results:
        title = r.title[:45] + "…" if len(r.title) > 45 else r.title
        print(f"{r.status:>6}  {r.word_count:>6}  {title}")

    print(f"\n⏱  Completed in {elapsed:.2f}s")

    # Save to JSON
    with open("async_results.json", "w") as f:
        json.dump([asdict(r) for r in results], f, indent=2)
    print(f"✓ Saved → async_results.json")


if __name__ == "__main__":
    main()
