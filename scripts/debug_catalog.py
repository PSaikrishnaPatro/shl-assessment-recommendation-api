"""
Saves the fully JS-rendered catalog page HTML so we can inspect
the real CSS selectors before writing the actual scraper.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ))
        url = "https://www.shl.com/solutions/products/product-catalog/?start=0&type=1"
        print(f"Loading: {url}")
        page.goto(url, wait_until="networkidle", timeout=30000)

        # Save full rendered HTML
        html = page.content()
        Path("data/rendered_catalog.html").write_text(html, encoding="utf-8")
        print(f"Saved rendered HTML ({len(html)} chars) to data/rendered_catalog.html")

        # Print all table/tr/td related tags and classes we can find
        print("\n--- Searching for any table or product-list elements ---")
        for sel in ["table", "tr", "[class*='product']", "[class*='catalogue']",
                    "[class*='catalog']", "[class*='custom']", "[class*='table']"]:
            els = page.query_selector_all(sel)
            if els:
                print(f"  '{sel}' -> {len(els)} elements found")
                if els and len(els) <= 3:
                    for el in els:
                        print(f"     class='{el.get_attribute('class')}'")

        browser.close()

if __name__ == "__main__":
    main()
