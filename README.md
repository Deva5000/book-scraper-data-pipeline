# 📚 The Polite Scraper

A Python-based web scraping project that extracts book information from [Books to Scrape](https://books.toscrape.com/), cleans and validates the collected data, and exports it into JSON, CSV, and Excel formats.

## 🚀 Features

- Scrapes multiple catalogue pages.
- Extracts individual book details.
- Uses caching to reduce unnecessary website requests.
- Avoids duplicate book URLs.
- Cleans and validates scraped records.
- Tracks failed records and scraping errors.
- Generates automated JSON scraping reports.
- Exports validated data into CSV and Excel.
- Organizes output files for easy analysis.

## 🛠️ Technologies Used

- Python
- Requests
- BeautifulSoup4
- Pandas
- OpenPyXL
- JSON
- CSV

## 📁 Project Structure

```text
scraper/
│
├── src/
│   ├── main.py
│   ├── clean_validate.py
│   ├── run_report.py
│   └── export_data.py
│
├── cache/
│   └── books/
│
├── output/
│   ├── raw-books.json
│   ├── books.json
│   ├── errors.json
│   ├── scraping-report.json
│   ├── books.csv
│   └── books.xlsx
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation

**1. Clone the repository**

```bash
git clone https://github.com/Deva5000/book-scraper-data-pipeline.git

cd book-scraper-data-pipeline
```

**2. Create a virtual environment**

```bash
python3 -m venv .venv
```

**3. Activate the environment**

Mac/Linux:

```bash
source .venv/bin/activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

## ▶️ Running the Project

Run the following scripts from the project root directory in the order required by the pipeline:

```bash
python src/main.py
python src/clean_validate.py
python src/run_report.py
python src/export_data.py
```

## 📊 Project Results

Successfully tested with:

| Metric | Result |
|---|---:|
| Catalogue pages discovered | 3 |
| Books discovered | 60 |
| Validated records | 60 |
| Validation errors | 0 |
| CSV records | 60 |
| Excel records | 60 |

## 📂 Output Formats

- **JSON:** Structured scraped book records.
- **CSV:** Tabular data for analysis.
- **Excel:** Spreadsheet format for viewing and reporting.
- **Scraping Report:** Summary of scraping and validation results.

## 🎯 Project Objective

The objective of this project is to demonstrate practical web scraping, data extraction, caching, data cleaning, validation, error handling, and automated data export using Python.

## 👨‍💻 Author

**Devdatta Desai**

AI & Data Science Student

---

*Built as a Python web scraping and data processing project.*
