"""
Scrapes the SHL Individual Test Solutions catalog using Playwright,
which actually executes JavaScript so we get the real table data.

Run once to produce data/catalog.json.
Usage:
    python scripts/scrape_catalog.py
"""

import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

BASE_URL = "https://www.shl.com/solutions/products/product-catalog/"
OUTPUT_PATH = Path("data/catalog.json")

# Map single letter codes to human-readable test type names
TEST_TYPE_MAP = {
    "A": "Ability & Aptitude",
    "B": "Biodata & Situational Judgement",
    "C": "Competencies",
    "D": "Development & 360",
    "E": "Assessment Exercises",
    "K": "Knowledge & Skills",
    "P": "Personality & Behavior",
    "S": "Simulations",
}


def scrape_page(page, start: int) -> list[dict]:
    """Fetch one page of the catalog table and return list of assessment dicts."""
    url = f"{BASE_URL}?start={start}&type=1"
    print(f"  Fetching: {url}")
    page.goto(url, wait_until="networkidle", timeout=30000)

    # Wait for the product table to appear
    try:
        page.wait_for_selector("table.custom-table tbody tr", timeout=15000)
    except PlaywrightTimeout:
        print(f"  No table found at start={start}, may have reached end.")
        return []

    rows = page.query_selector_all("table.custom-table tbody tr")
    results = []

    for row in rows:
        try:
            # Name and URL from first <td> <a>
            link_el = row.query_selector("td:first-child a")
            if not link_el:
                continue
            name = link_el.inner_text().strip()
            href = link_el.get_attribute("href") or ""
            if href.startswith("/"):
                url_full = "https://www.shl.com" + href
            else:
                url_full = href

            # Test type letters from the colored dot/badge spans
            type_els = row.query_selector_all("td span[class*='catalogue__circle']")
            test_types = []
            for el in type_els:
                letter = el.inner_text().strip()
                if letter:
                    test_types.append(letter)

            # Remote/adaptive flags (last two tick columns)
            cells = row.query_selector_all("td")
            remote_testing = False
            adaptive_irt = False
            if len(cells) >= 3:
                remote_testing = bool(cells[-2].query_selector("span.-yes"))
                adaptive_irt = bool(cells[-1].query_selector("span.-yes"))

            results.append({
                "name": name,
                "url": url_full,
                "test_types": test_types,      # list of letters e.g. ["K"]
                "test_type": test_types[0] if test_types else "",  # primary letter
                "remote_testing": remote_testing,
                "adaptive_irt": adaptive_irt,
                "description": "",  # filled in by detail scraper if needed
            })
        except Exception as e:
            print(f"  Row parse error: {e}")
            continue

    return results


def scrape_all() -> list[dict]:
    all_items = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        )
        page = ctx.new_page()

        start = 0
        step = 12  # SHL catalog shows 12 items per page
        consecutive_empty = 0

        while True:
            items = scrape_page(page, start)
            if not items:
                consecutive_empty += 1
                if consecutive_empty >= 2:
                    print("Two empty pages in a row — stopping.")
                    break
            else:
                consecutive_empty = 0
                # Deduplicate by URL before adding
                existing_urls = {i["url"] for i in all_items}
                new_items = [i for i in items if i["url"] not in existing_urls]
                all_items.extend(new_items)
                print(f"  Got {len(new_items)} new items (total: {len(all_items)})")

            start += step
            time.sleep(1)  # be polite

        browser.close()

    return all_items


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    print("Starting SHL catalog scrape (Individual Test Solutions only)...")
    items = scrape_all()

    if not items:
        print("ERROR: No items scraped. Check selectors or network.")
        return

    # Enrich test_type with human-readable label
    for item in items:
        item["test_type_label"] = TEST_TYPE_MAP.get(item["test_type"], item["test_type"])

    OUTPUT_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False))
    print(f"\nDone! Saved {len(items)} assessments to {OUTPUT_PATH}")

    # Print a few samples
    print("\nSample entries:")
    for item in items[:3]:
        print(f"  {item['name']} | {item['test_type']} | {item['url']}")


if __name__ == "__main__":
    main()
