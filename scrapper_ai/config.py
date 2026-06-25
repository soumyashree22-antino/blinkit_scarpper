"""
Configuration for Blinkit Scraper AI.
"""

import os
import logging
from dotenv import load_dotenv

load_dotenv()

QUERY = "honey"
TOP_N = 20
LAT = "12.9157744"
LON = "77.6516108"

# Paths
DB_PATH = os.path.join("data", "blinkit.db")
LOG_PATH = os.path.join("logs", "tracker.log")

# Retry settings
MAX_RETRIES = 3
RETRY_BACKOFF = 2.0  # seconds

# Email Settings
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
TARGET_EMAIL = os.getenv("TARGET_EMAIL", "")

# Target URL
API_URL = "https://blinkit.com/v1/layout/search"

BASE_HEADERS = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9",
    "app_client": "consumer_web",
    "app_version": "1010101010",
    "auth_key": "c761ec3633c22afad934fb17a66385c1c06c5472b4898b866b7306186d0bb477",
    "content-type": "application/json",
    "device_id": "82791e5eeef8601d",
    "lat": LAT,
    "lon": LON,
    "origin": "https://blinkit.com",
    "referer": "https://blinkit.com/s/?q=honey",
    "rn_bundle_version": "1009003012",
    "sec-ch-ua": '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "session_uuid": "8a0b4740-c0ea-477d-ad2f-70a7ea9dbc68",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "web_app_version": "1008010016",
    "access_token": "v2::35bb53d3-4671-41b2-b5f1-3a071f987e76"
}
