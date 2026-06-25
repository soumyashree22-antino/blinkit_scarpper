import asyncio
import time
from typing import List, Dict, Any
from curl_cffi.requests import AsyncSession

import config

# Browsers to rotate through if we hit a 403
IMPERSONATE_TARGETS = ["chrome", "chrome131", "safari"]

async def fetch_pages(query: str = config.QUERY, lat: str = config.LAT, lon: str = config.LON) -> List[Dict[Any, Any]]:
    """
    Fetch raw search pages for the configured query.
    Handles pagination, retry with exponential backoff, and impersonation rotation.
    Returns a list of raw JSON response dictionaries.
    """
    pages = []
    offset = 0
    size = 12
    max_pages = 4  # Pagination guard
    
    for page_idx in range(max_pages):
        url = f"{config.API_URL}?offset={offset}&limit={size}&q={query}"
        # The user's successful cURL sent an empty payload, but we'll pass {} just in case
        payload = {}
        
        import uuid
        
        # Inject dynamic location into headers
        headers = dict(config.BASE_HEADERS)
        headers["lat"] = str(lat)
        headers["lon"] = str(lon)
        
        # We must REMOVE the access_token and randomize the session and device, 
        # otherwise Blinkit forces the search to be tied to the logged-in 
        # account's primary delivery address instead of our dynamic lat/lon.
        if "access_token" in headers:
            del headers["access_token"]
        headers["session_uuid"] = str(uuid.uuid4())
        headers["device_id"] = str(uuid.uuid4())[:16]  # 16 char hex string
        
        page_data = await _fetch_with_retries(url, payload, headers)
        if not page_data:
            break
            
        pages.append(page_data)
        
        # Check if we should stop. 
        # We stop if the response has fewer snippets than requested, 
        # meaning we hit the end of the results.
        # But we also stop if the parser has enough (handled gracefully since max_pages is small).
        # We will just fetch `max_pages` unless it's empty, and let the parser truncate.
        
        snippets = page_data.get("response", {}).get("snippets", [])
        if not snippets:
            break
            
        # Blinkit usually returns some non-product snippets, but 
        # if the total returned is small, we're probably done.
        if len(snippets) < size:
            break
            
        offset += size

    return pages

async def _fetch_with_retries(url: str, payload: dict, headers: dict) -> Dict[Any, Any] | None:
    for attempt in range(1, config.MAX_RETRIES + 1):
        target = IMPERSONATE_TARGETS[(attempt - 1) % len(IMPERSONATE_TARGETS)]
        try:
            async with AsyncSession(impersonate=target) as session:
                response = await session.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=15.0
                )
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        return data
                    except ValueError:
                        print(f"Attempt {attempt}: Response was not JSON")
                elif response.status_code == 403:
                    print(f"Attempt {attempt}: 403 Forbidden (Cloudflare block likely)")
                else:
                    print(f"Attempt {attempt}: HTTP {response.status_code}")
                    
        except Exception as e:
            print(f"Attempt {attempt}: Network error {type(e).__name__} - {e}")
            
        if attempt < config.MAX_RETRIES:
            sleep_time = config.RETRY_BACKOFF ** attempt
            print(f"Sleeping {sleep_time}s before retry...")
            await asyncio.sleep(sleep_time)
            
    print(f"Failed to fetch {url} after {config.MAX_RETRIES} attempts.")
    return None
