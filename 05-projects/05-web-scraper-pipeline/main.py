"""
Web Scraper → Google Sheets Pipeline
──────────────────────────────────────
Scrapes books.toscrape.com with Playwright → cleans data with Pandas
→ writes to Google Sheets. Demo mode prints results if Sheets not configured.

Usage:
    pip install -r requirements.txt
    playwright install chromium
    cp .env.example .env      # fill in GOOGLE_SHEETS_ID, GOOGLE_CREDENTIALS_JSON
    python main.py
"""

import os
import json
import asyncio
import logging
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path

import pandas as pd
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

SHEETS_ID      = os.getenv("GOOGLE_SHEETS_ID", "")
CREDENTIALS    = os.getenv("GOOGLE_CREDENTIALS_JSON", "./credentials.json")
SHEET_NAME     = os.getenv("SHEET_NAME", "Products")
TARGET_URL     = os.getenv("TARGET_URL", "https://books.toscrape.com")
MAX_PAGES      = int(os.getenv("MAX_PAGES", "3"))


# ── Data Model ─────────────────────────────────────────────────────────────────

@dataclass
class Book:
    title: str
    price: float
    rating: int       # 1-5 stars
    availability: str
    category: str
    url: str
    scraped_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


# ── Scraper (Playwright) ───────────────────────────────────────────────────────

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


async def scrape_books(max_pages: int = MAX_PAGES) -> list[Book]:
    """Scrape books from books.toscrape.com across multiple pages."""
    books = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Block images and fonts for speed
        await page.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2}", lambda r: r.abort())

        current_url = TARGET_URL
        page_num = 0

        while current_url and page_num < max_pages:
            page_num += 1
            log.info(f"  Scraping page {page_num}: {current_url}")
            await page.goto(current_url, wait_until="domcontentloaded")

            # Scrape all book cards on the page
            articles = await page.query_selector_all("article.product_pod")

            for article in articles:
                try:
                    title_el   = await article.query_selector("h3 > a")
                    price_el   = await article.query_selector("p.price_color")
                    rating_el  = await article.query_selector("p.star-rating")
                    avail_el   = await article.query_selector("p.availability")
                    href       = await title_el.get_attribute("href") if title_el else ""

                    title  = await title_el.get_attribute("title") if title_el else ""
                    price_text = await price_el.inner_text() if price_el else "£0"
                    price  = float("".join(c for c in price_text if c.isdigit() or c == "."))
                    rating_class = await rating_el.get_attribute("class") if rating_el else ""
                    rating = RATING_MAP.get(rating_class.split()[-1], 0) if rating_class else 0
                    avail  = (await avail_el.inner_text()).strip() if avail_el else ""

                    # Build full URL
                    book_url = f"{TARGET_URL}/catalogue/{href.replace('../', '')}" if href else ""

                    books.append(Book(
                        title=title,
                        price=price,
                        rating=rating,
                        availability=avail,
                        category="books",
                        url=book_url,
                    ))
                except Exception as e:
                    log.debug(f"Error parsing book: {e}")

            # Find next page link
            next_btn = await page.query_selector("li.next > a")
            if next_btn:
                next_href = await next_btn.get_attribute("href")
                # Handle relative URLs
                if page_num == 1:
                    current_url = f"{TARGET_URL}/catalogue/{next_href}"
                else:
                    base = current_url.rsplit("/", 1)[0]
                    current_url = f"{base}/{next_href}"
            else:
                current_url = None

            await asyncio.sleep(1)  # be polite

        await browser.close()

    log.info(f"Scraped {len(books)} books total")
    return books


# ── Data Cleaning (Pandas) ────────────────────────────────────────────────────

def clean_data(books: list[Book]) -> pd.DataFrame:
    """Clean and enrich scraped data with Pandas."""
    df = pd.DataFrame([asdict(b) for b in books])

    if df.empty:
        return df

    # Remove duplicates
    before = len(df)
    df = df.drop_duplicates(subset=["title", "price"])
    log.info(f"  Removed {before - len(df)} duplicates")

    # Add derived columns
    df["price_band"] = pd.cut(
        df["price"],
        bins=[0, 10, 25, 50, float("inf")],
        labels=["budget (<£10)", "mid (£10-25)", "premium (£25-50)", "luxury (£50+)"],
    )
    df["high_rated"] = df["rating"] >= 4
    df["in_stock"] = df["availability"].str.contains("In stock", case=False, na=False)

    # Sort by rating desc, price asc
    df = df.sort_values(["rating", "price"], ascending=[False, True]).reset_index(drop=True)

    log.info(f"  Final dataset: {len(df)} books")
    log.info(f"  Avg price: £{df['price'].mean():.2f}")
    log.info(f"  High rated (4+★): {df['high_rated'].sum()}")
    log.info(f"  In stock: {df['in_stock'].sum()}")

    return df


# ── Google Sheets Writer ───────────────────────────────────────────────────────

def write_to_sheets(df: pd.DataFrame) -> bool:
    """Write DataFrame to Google Sheets."""
    if not SHEETS_ID or not Path(CREDENTIALS).exists():
        log.warning("Google Sheets not configured — skipping upload")
        return False

    try:
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_file(CREDENTIALS, scopes=scopes)
        gc = gspread.authorize(creds)
        sh = gc.open_by_key(SHEETS_ID)

        # Get or create the worksheet
        try:
            ws = sh.worksheet(SHEET_NAME)
            ws.clear()
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=SHEET_NAME, rows=1000, cols=20)

        # Write header + data
        df_upload = df.drop(columns=["scraped_at"], errors="ignore")
        df_upload["price_band"] = df_upload["price_band"].astype(str)

        headers = list(df_upload.columns)
        rows = df_upload.values.tolist()

        ws.update([headers] + [[str(v) for v in row] for row in rows])

        # Format header row (bold)
        ws.format("A1:Z1", {"textFormat": {"bold": True}, "backgroundColor": {"red": 0.2, "green": 0.5, "blue": 0.9}})

        log.info(f"✅ Written {len(rows)} rows to Google Sheets: {SHEET_NAME}")
        return True

    except Exception as e:
        log.error(f"Google Sheets error: {e}")
        return False


def save_to_csv(df: pd.DataFrame) -> Path:
    """Save DataFrame to CSV as backup."""
    path = Path(f"scraped_books_{datetime.now().strftime('%Y%m%d_%H%M')}.csv")
    df.to_csv(path, index=False)
    log.info(f"📁 CSV saved: {path}")
    return path


# ── Main ──────────────────────────────────────────────────────────────────────

async def main():
    print("🔄 Web Scraper → Google Sheets Pipeline\n")
    print(f"   Target: {TARGET_URL}")
    print(f"   Pages: {MAX_PAGES}")
    print(f"   Google Sheets: {'configured ✅' if SHEETS_ID else 'not configured (CSV only)'}\n")

    # 1. Scrape
    log.info("Step 1: Scraping…")
    books = await scrape_books()

    if not books:
        log.error("No books scraped. Check the target URL.")
        return

    # 2. Clean
    log.info("\nStep 2: Cleaning data…")
    df = clean_data(books)

    # 3. Show preview
    print("\n📋 Data Preview (top 5):")
    print(df[["title", "price", "rating", "price_band", "in_stock"]].head().to_string(index=False))

    # 4. Save CSV
    csv_path = save_to_csv(df)

    # 5. Upload to Sheets
    log.info("\nStep 3: Uploading to Google Sheets…")
    uploaded = write_to_sheets(df)

    print(f"\n✅ Pipeline complete!")
    print(f"   Books scraped: {len(df)}")
    print(f"   CSV: {csv_path}")
    if uploaded:
        print(f"   Sheets: https://docs.google.com/spreadsheets/d/{SHEETS_ID}")
    else:
        print("   Sheets: skipped (configure GOOGLE_SHEETS_ID + credentials.json)")

    # Return summary for n8n integration
    return {
        "books_scraped": len(df),
        "csv_path": str(csv_path),
        "sheets_uploaded": uploaded,
        "avg_price": round(float(df["price"].mean()), 2),
        "high_rated_count": int(df["high_rated"].sum()),
    }


if __name__ == "__main__":
    asyncio.run(main())
