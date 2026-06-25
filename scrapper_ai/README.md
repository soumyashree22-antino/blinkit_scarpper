# Scrapper AI: Blinkit Hourly Top-20 Tracker

Scrapes the top 20 products for the search query `honey` on Blinkit.
Uses TLS-impersonation via `curl_cffi` to natively bypass Cloudflare without requiring a headless browser or proxy!

## Features
- **Idempotent Runs**: Each execution tracks the current top 20 items and stores them into SQLite.
- **Diffing**: Compares the latest run to the previous run, alerting on New, Dropped, Rank Changes, and Price Changes.
- **Ads included**: Sponsored products visually placed in the grid are preserved in the exact visual rank. Both organic and sponsored listings use the `product_card_snippet_type_2` widget type.

## Setup
```bash
cd c:/Users/gcv/Desktop/blinkit_scrapping/scrapper_ai
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Usage
Run a single scrape and diff:
```bash
python main.py
```

Run continuously (every hour) for testing:
```bash
python main.py --loop
```

## Cron
To run this hourly via Windows Task Scheduler or cron:
```bash
0 * * * * cd C:/Users/gcv/Desktop/blinkit_scrapping/scrapper_ai && venv/Scripts/python main.py >> logs/cron.log 2>&1
```
