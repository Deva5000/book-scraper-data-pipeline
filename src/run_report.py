
import json
from pathlib import Path
from datetime import datetime

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

BOOKS_FILE = OUTPUT_DIR / "books.json"
RAW_FILE = OUTPUT_DIR / "raw-books.json"
ERRORS_FILE = OUTPUT_DIR / "errors.json"


def load_json(file_path):
    if not file_path.exists():
        return []

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_report():

    books = load_json(BOOKS_FILE)
    raw_books = load_json(RAW_FILE)
    errors = load_json(ERRORS_FILE)

    # Calculate statistics
    total_books = len(raw_books)
    valid_books = len(books)
    invalid_books = len(errors)

    urls = [
        book.get("product_url")
        for book in raw_books
        if book.get("product_url")
    ]

    unique_urls = len(set(urls))
    duplicates = len(urls) - unique_urls

    successful_pages = len(set(
        book.get("source_page")
        for book in raw_books
        if book.get("source_page")
    ))

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # Generate report
    report = {
        "report_generated_at": timestamp,
        "total_books_discovered": total_books,
        "successfully_fetched_catalogue_pages": successful_pages,
        "valid_records": valid_books,
        "invalid_records": invalid_books,
        "unique_urls": unique_urls,
        "duplicate_records": duplicates,
        "total_errors": len(errors)
    }

    # Save report
    report_file = OUTPUT_DIR / "scraping-report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # Display report
    print("\n========== SCRAPING REPORT ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nReport saved:", report_file)
    print("\nReport generation completed!")


if __name__ == "__main__":
    generate_report()
