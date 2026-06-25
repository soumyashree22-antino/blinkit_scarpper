# Blinkit Top 20 Scraper

A lightweight Python tool that fetches the **live Top 20 search results** from [Blinkit](https://blinkit.com) for any given query — without getting blocked by Cloudflare.

## How It Works

Instead of loading the heavy visual website, the scraper talks directly to Blinkit's internal search API. It uses `curl_cffi` to impersonate a real Chrome browser at the network level, bypassing Cloudflare's bot detection completely.

## Features

- ✅ Fetches live Top 20 products for any search query
- ✅ Extracts name, variant, price, MRP, discount, and stock status
- ✅ Exposes data via a **FastAPI REST endpoint**
- ✅ Handles pagination automatically (Blinkit serves 12 items per page)
- ✅ Cloudflare bypass using `curl_cffi` Chrome impersonation

## Project Structure

```
scrapper_ai/
├── api.py          # FastAPI server — the main entry point
├── client.py       # Fetches raw pages from the Blinkit API
├── parser.py       # Extracts Product objects from raw JSON
├── config.py       # Constants (headers, query, limits)
├── main.py         # CLI runner (prints Top 20 to terminal)
├── requirements.txt
└── tests/          # Unit tests
```

## Setup

```bash
cd scrapper_ai
pip install -r requirements.txt
```

## Usage

### Option 1: Run as a REST API (recommended)

```bash
python -m uvicorn api:app --reload
```

Then open your browser at:
- **Results**: `http://localhost:8000/api/search?query=honey`
- **Swagger Docs**: `http://localhost:8000/docs`

### Option 2: Run as a CLI script

```bash
python main.py
```

## API

```
GET /api/search?query={term}
```

**Example Response:**
```json
[
  {
    "rank": 1,
    "name": "Dabur Honey",
    "variant": "250 g",
    "price": 115,
    "mrp": 125,
    "discount_text": "8% OFF",
    "in_stock": 1
  },
  ...
]
```
