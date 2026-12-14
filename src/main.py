
import requests
import time
import json
import hashlib

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime, timezone


# Website URL
START_URL = "https://books.toscrape.com/"

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
BOOK_CACHE_DIR = CACHE_DIR / "books"
OUTPUT_DIR = BASE_DIR / "output"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
BOOK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# User-Agent
HEADERS = {
    "User-Agent": "FlyRankInternship-A9/1.0 (Student Project)"
}

last_request_time = None


# ==========================================
# FETCH AND CACHE
# ==========================================

def fetch_page(url, cache_file):

    global last_request_time

    # Read cached HTML
    if cache_file.exists():

        html = cache_file.read_text(encoding="utf-8")

        print(f"CACHE HIT: {cache_file.name}")

        return html

    # Maintain minimum 0.5 second delay
    if last_request_time is not None:

        elapsed = time.monotonic() - last_request_time
        remaining = 0.5 - elapsed

        if remaining > 0:
            time.sleep(remaining)

    print(f"FETCH: {url}")

    try:

        last_request_time = time.monotonic()

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()

        html = response.text

        cache_file.write_text(
            html,
            encoding="utf-8"
        )

        print(f"Saved: {cache_file.name}")

        return html

    except requests.RequestException as error:

        print(f"Fetch failed: {url}")
        print(f"Reason: {error}")

        return None


# ==========================================
# STAGE 2: DISCOVER BOOK URLS
# ==========================================

def discover_books():

    current_url = START_URL

    all_books = []
    catalogue_pages = 0

    while current_url and catalogue_pages < 3:

        catalogue_pages += 1

        cache_file = CACHE_DIR / (
            f"catalogue-page-{catalogue_pages}.html"
        )

        html = fetch_page(current_url, cache_file)

        if html is None:
            break

        soup = BeautifulSoup(html, "html.parser")

        book_links = soup.select(
            "article.product_pod h3 a"
        )

        for link in book_links:

            href = link.get("href")

            if href:

                absolute_url = urljoin(
                    current_url,
                    href
                )

                all_books.append({
                    "product_url": absolute_url,
                    "source_page": current_url
                })

        print(
            f"Catalogue page {catalogue_pages}: "
            f"{len(book_links)} books"
        )

        next_link = soup.select_one("li.next a")

        if next_link and next_link.get("href"):

            current_url = urljoin(
                current_url,
                next_link["href"]
            )

        else:

            current_url = None

    # Remove duplicate product URLs
    unique_books = []
    seen_urls = set()

    for book in all_books:

        if book["product_url"] not in seen_urls:

            seen_urls.add(book["product_url"])
            unique_books.append(book)

    print(f"\nUnique books discovered: {len(unique_books)}")

    return unique_books


# ==========================================
# STAGE 3: EXTRACT BOOK DETAILS
# ==========================================

def extract_book(book):

    product_url = book["product_url"]
    source_page = book["source_page"]

    # Create a unique cache filename for every book
    filename = hashlib.sha256(
        product_url.encode("utf-8")
    ).hexdigest() + ".html"

    cache_file = BOOK_CACHE_DIR / filename

    # Download or read cached book page
    html = fetch_page(product_url, cache_file)

    if html is None:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # Find product information
    title_element = soup.select_one(
        "div.product_main h1"
    )

    price_element = soup.select_one(
        "div.product_main p.price_color"
    )

    availability_element = soup.select_one(
        "div.product_main p.instock.availability"
    )

    rating_element = soup.select_one(
        "div.product_main p.star-rating"
    )

    description_element = soup.select_one(
        "#product_description + p"
    )

    # Extract title
    title = (
        title_element.get_text(strip=True)
        if title_element else None
    )

    # Extract original price
    price_text = (
        price_element.get_text(strip=True)
        if price_element else None
    )

    # Extract availability
    availability_text = (
        availability_element.get_text(" ", strip=True)
        if availability_element else None
    )

    # Extract rating
    rating_text = None

    if rating_element:

        rating_classes = rating_element.get("class", [])

        for class_name in rating_classes:

            if class_name != "star-rating":
                rating_text = class_name
                break

    # Extract description
    # Missing description must remain None
    description = (
        description_element.get_text(" ", strip=True)
        if description_element else None
    )

    # Create raw record with eight fields
    raw_record = {

        "title": title,

        "product_url": product_url,

        "price_text": price_text,

        "availability_text": availability_text,

        "rating_text": rating_text,

        "description": description,

        "source_page": source_page,

        "fetched_at": datetime.now(
            timezone.utc
        ).isoformat()

    }

    return raw_record


# ==========================================
# SAVE RAW RECORDS
# ==========================================

def save_raw_records(records):

    output_file = OUTPUT_DIR / "raw-books.json"

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            records,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nRaw records saved to: {output_file}")


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n========== THE POLITE SCRAPER ==========\n")

    # Discover all books
    books = discover_books()

    raw_records = []

    failed_pages = 0

    # Visit each individual book
    for index, book in enumerate(books, start=1):

        print(
            f"\nProcessing book {index}/{len(books)}"
        )

        record = extract_book(book)

        if record:

            raw_records.append(record)

        else:

            failed_pages += 1

    # Save extracted data
    save_raw_records(raw_records)

    print("\n========== EXTRACTION SUMMARY ==========")

    print(f"detail_pages={len(raw_records)}")
    print(f"failed_pages={failed_pages}")

    # Display one complete record
    if raw_records:

        print("\n========== SAMPLE BOOK RECORD ==========")

        print(
            json.dumps(
                raw_records[0],
                indent=4,
                ensure_ascii=False
            )
        )

    print("\nScraping completed!")
