
import json
import re

from pathlib import Path
from decimal import Decimal, InvalidOperation
from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "output" / "raw-books.json"

BOOKS_FILE = BASE_DIR / "output" / "books.json"

ERRORS_FILE = BASE_DIR / "output" / "errors.json"


# ==========================================
# STEP 1: DEFINE THE RECORD SCHEMA
# ==========================================

class BookRecord(BaseModel):

    title: str

    product_url: str

    price_text: str

    price_gbp: float = Field(gt=0, allow_inf_nan=False)

    availability_text: str

    rating_text: str

    description: str | None = None

    source_page: str

    fetched_at: datetime

    @field_validator("product_url", "source_page")
    @classmethod
    def validate_urls(cls, value):

        parsed = urlsplit(value)

        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("URL must be an absolute HTTPS URL")

        return value

    @field_validator("title", "price_text", "availability_text", "rating_text")
    @classmethod
    def validate_non_empty(cls, value):

        if not value.strip():
            raise ValueError("Field cannot be empty")

        return value.strip()


# ==========================================
# STEP 2: NORMALIZE PRICE
# ==========================================

def normalize_price(price_text):

    # Remove currency symbols and other characters
    cleaned_price = re.sub(
        r"[^0-9.]",
        "",
        price_text
    )

    try:

        price = Decimal(cleaned_price)

        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be a positive number")

        return float(price)

    except (InvalidOperation, ValueError):

        raise ValueError(
            f"Invalid price format: {price_text}"
        )


# ==========================================
# STEP 3: CLEAN AND VALIDATE RECORDS
# ==========================================

def process_records():

    # Read raw records
    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        raw_records = json.load(file)

    valid_records = []
    errors = []

    seen_urls = set()

    duplicate_count = 0

    # Process each book separately
    for index, raw_record in enumerate(raw_records, start=1):

        try:

            # Get canonical product URL
            product_url = raw_record["product_url"]

            # Remove duplicate books
            if product_url in seen_urls:

                duplicate_count += 1

                errors.append({
                    "record_number": index,
                    "product_url": product_url,
                    "reason": "Duplicate product URL"
                })

                continue

            # Normalize original price
            price_gbp = normalize_price(
                raw_record["price_text"]
            )

            # Create clean record
            clean_record = {
                **raw_record,
                "price_gbp": price_gbp
            }

            # Validate using Pydantic
            validated_book = BookRecord.model_validate(
                clean_record
            )

            # Convert validated model into JSON-ready data
            valid_records.append(
                validated_book.model_dump(mode="json")
            )

            seen_urls.add(product_url)

        except Exception as error:

            errors.append({
                "record_number": index,
                "product_url": raw_record.get("product_url"),
                "reason": str(error)
            })

    # ======================================
    # STEP 4: SAVE VALID RECORDS
    # ======================================

    with BOOKS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            valid_records,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ======================================
    # STEP 5: SAVE INVALID RECORDS
    # ======================================

    with ERRORS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            errors,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ======================================
    # STEP 6: PRINT SUMMARY
    # ======================================

    print("\n========== VALIDATION SUMMARY ==========")

    print(f"Raw records: {len(raw_records)}")

    print(f"Valid records: {len(valid_records)}")

    print(f"Invalid records: {len(errors) - duplicate_count}")

    print(f"Duplicates skipped: {duplicate_count}")

    print(f"Total errors: {len(errors)}")

    print("\nFiles generated:")

    print("output/books.json")

    print("output/errors.json")

    print("\nData cleaning completed!")


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    process_records()
