
import json
import pandas as pd
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

BOOKS_FILE = OUTPUT_DIR / "books.json"


def export_data():

    if not BOOKS_FILE.exists():
        print("ERROR: books.json not found!")
        return

    # Load validated book records
    with open(BOOKS_FILE, "r", encoding="utf-8") as file:
        books = json.load(file)

    if not books:
        print("No book records available for export.")
        return

    # Convert JSON records into DataFrame
    df = pd.DataFrame(books)

    # Export CSV
    csv_file = OUTPUT_DIR / "books.csv"
    df.to_csv(csv_file, index=False, encoding="utf-8-sig")

    # Export Excel
    excel_file = OUTPUT_DIR / "books.xlsx"
    df.to_excel(excel_file, index=False, engine="openpyxl")

    print("\n========== DATA EXPORT SUMMARY ==========")
    print(f"Total records exported: {len(df)}")
    print(f"CSV file: {csv_file}")
    print(f"Excel file: {excel_file}")
    print("\nData export completed successfully!")


if __name__ == "__main__":
    export_data()
