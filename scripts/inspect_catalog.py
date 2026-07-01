"""
Step 1 of scraping: just fetch the raw HTML and save it locally so we can
inspect the real page structure (table rows, CSS classes, pagination links)
before writing the actual parser. Don't skip this step -- guessing at
selectors wastes more time than looking at the real HTML once.
"""
import requests

HEADERS = {
    # Some sites block requests that don't look like they come from a real browser.
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}

# Individual Test Solutions, first page (start=0)
URL = "https://www.shl.com/solutions/products/product-catalog/?start=0&type=1"

def main():
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    print("Status code:", resp.status_code)
    print("Content length:", len(resp.text))

    with open("data/raw_catalog_page0.html", "w", encoding="utf-8") as f:
        f.write(resp.text)

    print("Saved to data/raw_catalog_page0.html -- open it and search for the assessment table.")

if __name__ == "__main__":
    main()
