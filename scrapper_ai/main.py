import argparse
import asyncio
import sys
import datetime

import config
import client
import parser
import store
import diff
import geo

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def get_timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

async def run_once(query: str, lat: str = config.LAT, lon: str = config.LON) -> bool:
    """
    Execute one full scrape, save it to DB, and print the diff.
    """
    print(f"[{get_timestamp()}] Fetching top {config.TOP_N} results for query: '{query}' at {lat},{lon}...\n")
    
    # 1. Fetch
    pages = await client.fetch_pages(query=query, lat=lat, lon=lon)
    if not pages:
        print(f"[{get_timestamp()}] ERROR: Fetch returned 0 pages.")
        store.save_run(query, [], http_status=403, lat=lat, lon=lon)
        return False
        
    http_status = 200
    
    # 2. Parse
    products = parser.parse_pages(pages)
    
    if not products:
        print(f"[{get_timestamp()}] WARNING: Extracted 0 products.")
        store.save_run(query, [], http_status=http_status, lat=lat, lon=lon)
        return False
        
    # 3. Retrieve Previous Run
    previous_products = store.get_latest_run_products(query, lat=lat, lon=lon)
    
    # 4. Store current run
    run_id = store.save_run(query, products, http_status=http_status, lat=lat, lon=lon)
    print(f"[{get_timestamp()}] Run {run_id} saved. {len(products)} products recorded.")
    
    # 5. Diff & Print
    if previous_products is None:
        print(f"[{get_timestamp()}] Baseline captured. No previous run to compare for this location.")
    else:
        d = diff.compare(latest=products, previous=previous_products)
        diff_str = diff.format_diff(d)
        print(f"\n[{get_timestamp()}] --- TRACKING DIFF ---")
        for line in diff_str.split('\n'):
            print(f"[{get_timestamp()}] {line}")
        print(f"[{get_timestamp()}] ----------------------\n")
        
    # Still print the snapshot
    for p in products:
        stock_status = "In Stock" if p.in_stock else "Out of Stock"
        print(f"{p.rank}. {p.name} | {p.variant} | Rs. {p.price} (MRP: Rs. {p.mrp}) | {stock_status}")
        
    print(f"\nTotal items retrieved: {len(products)}")
    return True

async def async_main():
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("--loop", action="store_true", help="Run continuously every hour")
    arg_parser.add_argument("--query", type=str, default=None, help="Product query")
    arg_parser.add_argument("--location", type=str, default=None, help="Location Name (e.g. 'Mumbai')")
    arg_parser.add_argument("--lat", type=str, default=None, help="Latitude")
    arg_parser.add_argument("--lon", type=str, default=None, help="Longitude")
    args = arg_parser.parse_args()
    
    # Initialize DB
    store.init_db()
    
    query = args.query
    if not query:
        query = input("Enter product name to search (e.g. 'honey'): ").strip()
        if not query:
            query = config.QUERY
            
    location_name = args.location
    lat, lon = args.lat, args.lon
    
    if not location_name and not (lat and lon):
        location_name = input("Enter location (e.g. 'Andheri West, Mumbai'): ").strip()
        
    if location_name:
        coords = geo.get_coordinates(location_name)
        if not coords:
            print(f"[{get_timestamp()}] ERROR: Could not resolve coordinates for location: {location_name}")
            sys.exit(1)
        lat, lon = coords
        print(f"[{get_timestamp()}] Geocoded '{location_name}' -> Lat: {lat}, Lon: {lon}")
    elif not (lat and lon):
        lat, lon = config.LAT, config.LON
    
    if args.loop:
        print(f"[{get_timestamp()}] Starting loop mode (running every hour)...")
        while True:
            await run_once(query=query, lat=lat, lon=lon)
            print(f"[{get_timestamp()}] Sleeping for 3600 seconds...")
            await asyncio.sleep(3600)
    else:
        success = await run_once(query=query, lat=lat, lon=lon)
        if not success:
            sys.exit(1)

def main():
    asyncio.run(async_main())

if __name__ == "__main__":
    main()
