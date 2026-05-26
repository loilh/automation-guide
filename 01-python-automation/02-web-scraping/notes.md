# Web Scraping

> **Track:** Python Automation  
> **Difficulty:** Beginner → Intermediate  
> **Time:** ~3 hours  
> **Last updated:** 2026-05-26

---

## 🔴 Problem it Solves

Websites don't always offer APIs. But you need data:
- Track competitor prices daily
- Monitor job listings for keywords
- Collect research data from public sites
- Archive content before it disappears

Web scraping = programmatically reading and extracting data from web pages.

---

## 📖 Theory

### How a webpage loads

```
Your script                  Web Server
    │──── GET https://site.com/page ────→│
    │←──── HTML (+ CSS + JS links) ─────│

Two types of pages:
  Static  → HTML returned directly → use requests + BeautifulSoup
  Dynamic → HTML built by JavaScript → use Playwright (headless browser)
```

### The Right Tool

| Site type | Tool | Speed | Complexity |
|---|---|---|---|
| Static HTML | `requests` + `BeautifulSoup` | ⚡ Fast | Easy |
| Requires JS | `playwright` or `selenium` | 🐢 Slower | Medium |
| APIs (JSON) | `requests` or `httpx` | ⚡⚡ | Easiest |
| Large scale | `scrapy` framework | ⚡ Fast + parallel | Hard |

---

## 🔑 Key Concepts

| Term | What it means |
|---|---|
| `requests.get(url)` | Fetch a page's HTML |
| `BeautifulSoup(html, "html.parser")` | Parse HTML into a searchable tree |
| `soup.find("div", class_="price")` | Find first matching element |
| `soup.find_all("a")` | Find all `<a>` tags |
| `element.text` | Get the text inside an HTML element |
| `element["href"]` | Get an attribute value |
| `CSS selector` | `soup.select(".product-card h2")` — like browser DevTools |
| User-Agent header | Identify your scraper as a browser (avoid blocks) |
| Rate limiting | Add `time.sleep()` between requests — be polite |

---

## 💡 Examples

### Basic scraper — extract headlines

```python
import requests
from bs4 import BeautifulSoup

url = "https://news.ycombinator.com"
headers = {"User-Agent": "Mozilla/5.0 (compatible; MyScraper/1.0)"}

response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()  # raises on 4xx/5xx

soup = BeautifulSoup(response.text, "html.parser")

# Find all story titles
titles = soup.select(".titleline > a")
for i, title in enumerate(titles[:10], 1):
    print(f"{i:2}. {title.text}")
    print(f"    {title['href']}\n")
```

### Scrape to CSV

```python
import csv
import requests
from bs4 import BeautifulSoup
from pathlib import Path

def scrape_to_csv(url: str, output: str = "output.csv"):
    response = requests.get(url, headers={"User-Agent": "MyScraper/1.0"})
    soup = BeautifulSoup(response.text, "html.parser")

    rows = []
    for item in soup.select(".product"):
        rows.append({
            "name":  item.select_one(".name").text.strip(),
            "price": item.select_one(".price").text.strip(),
            "url":   item.select_one("a")["href"],
        })

    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "price", "url"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"✓ Saved {len(rows)} items to {output}")
```

---

## ⚙️ Scripts in `examples/`

| Script | What it does |
|---|---|
| `basic_scraper.py` | Fetch page + extract data with BeautifulSoup |
| `async_scraper.py` | Scrape multiple pages concurrently with `httpx` + `asyncio` |
| `scrape_to_csv.py` | Scrape product list → save to CSV |

---

## 🌍 Real-World Use Cases

| Use Case | Approach |
|---|---|
| Price monitoring (Amazon, Shopee) | Schedule scraper → compare → alert if price drops |
| Job board aggregation | Scrape multiple job sites → deduplicate → Slack notify |
| Real estate listings | Scrape → filter by criteria → email daily digest |
| Competitor monitoring | Track product pages for changes |

---

## ⚠️ Common Mistakes & Ethics

- **Not adding delays** → IP ban. Always `time.sleep(1-3)` between requests
- **Ignoring robots.txt** → check `site.com/robots.txt` first
- **Scraping personal data** → privacy/legal issue — be careful
- **Not handling errors** → always check `response.raise_for_status()`
- **Hardcoding CSS selectors** → sites change layout — monitor for breakage

---

## 🔗 What's Next

- [Browser Automation](../06-browser-automation/notes.md) — for JS-heavy sites
- [APIs & HTTP](../03-apis-and-http/notes.md) — when the site has an API, use it instead
- [Project: Price Monitor](../../05-projects/01-price-monitor/) — full project
