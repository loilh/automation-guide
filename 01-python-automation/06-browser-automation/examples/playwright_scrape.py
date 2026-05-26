"""
playwright_scrape.py
────────────────────
Automate a real browser to scrape JavaScript-rendered pages,
fill forms, click buttons, and take screenshots.

Use Playwright when requests+BeautifulSoup fails because:
  - Page content is loaded by JavaScript (React, Vue, Angular)
  - You need to click/scroll/interact before content appears
  - Site requires login

Usage:
    pip install playwright
    playwright install chromium
    python playwright_scrape.py
"""

import asyncio
import json
from dataclasses import dataclass, asdict
from playwright.async_api import async_playwright, Page


@dataclass
class Product:
    name: str
    price: str
    rating: str


# ── Core helpers ──────────────────────────────────────────────────────────────

async def wait_and_get_text(page: Page, selector: str, default: str = "N/A") -> str:
    """Get text from an element, return default if not found."""
    try:
        el = await page.wait_for_selector(selector, timeout=5000)
        return (await el.inner_text()).strip()
    except Exception:
        return default


# ── Example 1: Scrape a JS-rendered page ─────────────────────────────────────

async def scrape_books(headless: bool = True) -> list[dict]:
    """
    Scrape books.toscrape.com — a JS-friendly scraping practice site.
    Navigates pages, extracts title + price + rating.
    """
    results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        page = await browser.new_page()

        # Block images/fonts to speed up scraping
        await page.route("**/*.{png,jpg,jpeg,gif,webp,woff,woff2}", lambda r: r.abort())

        url = "https://books.toscrape.com"
        print(f"🌐 Navigating to {url}…")
        await page.goto(url, wait_until="domcontentloaded")

        for page_num in range(1, 4):  # scrape 3 pages
            print(f"  Page {page_num}…")

            # Wait for book grid
            await page.wait_for_selector("article.product_pod")
            books = await page.query_selector_all("article.product_pod")

            for book in books:
                name  = await (await book.query_selector("h3 a")).get_attribute("title")
                price = await (await book.query_selector(".price_color")).inner_text()
                rating_el = await book.query_selector("p.star-rating")
                rating = await rating_el.get_attribute("class")  # e.g. "star-rating Three"
                rating = rating.split()[-1] if rating else "N/A"

                results.append(asdict(Product(name=name, price=price, rating=rating)))

            # Go to next page
            next_btn = await page.query_selector("li.next a")
            if next_btn and page_num < 3:
                await next_btn.click()
                await page.wait_for_load_state("domcontentloaded")

        await browser.close()

    return results


# ── Example 2: Fill a form and submit ────────────────────────────────────────

async def fill_form_example():
    """Fill and submit a form (demo with httpbin.org form)."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # visible browser
        page = await browser.new_page()

        await page.goto("https://httpbin.org/forms/post")

        # Fill form fields
        await page.fill('input[name="custname"]', "Loi Le")
        await page.fill('input[name="custtel"]', "+84123456789")
        await page.fill('input[name="custemail"]', "loi.le@herond.org")
        await page.select_option('select[name="size"]', "large")
        await page.check('input[value="cheese"]')

        # Take screenshot before submit
        await page.screenshot(path="form_filled.png")
        print("📸 Screenshot saved: form_filled.png")

        # Submit (commented out to avoid actual submission in demo)
        # await page.click('button[type="submit"]')
        # await page.wait_for_navigation()

        await browser.close()


# ── Example 3: Automated login ───────────────────────────────────────────────

async def login_and_scrape(url: str, username: str, password: str):
    """Login to a site and scrape content behind auth."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto(url)

        # Fill login form
        await page.fill("#username", username)
        await page.fill("#password", password)
        await page.click("#login-btn")

        # Wait for navigation after login
        await page.wait_for_url("**/dashboard")

        # Now scrape authenticated content
        content = await page.inner_text("main")
        print(content[:500])

        # Save session cookies for reuse
        cookies = await context.cookies()
        with open("session_cookies.json", "w") as f:
            json.dump(cookies, f)

        await browser.close()


# ── Main ──────────────────────────────────────────────────────────────────────

async def main():
    print("🎭 Playwright Browser Automation Demo\n")

    # 1. Scrape JS-rendered books site
    books = await scrape_books(headless=True)
    print(f"\n✓ Scraped {len(books)} books")
    for b in books[:5]:
        print(f"  {b['rating']:6} ⭐  {b['price']:8}  {b['name'][:50]}")

    # Save to JSON
    with open("books.json", "w") as f:
        json.dump(books, f, indent=2)
    print(f"\n✓ Saved → books.json")

    # 2. Form filling demo
    # await fill_form_example()


if __name__ == "__main__":
    asyncio.run(main())
