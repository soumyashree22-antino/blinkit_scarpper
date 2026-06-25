from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Optional
from pydantic import BaseModel
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
import client
import parser
import store
import diff
import geo
from parser import Product
import email_sender

scheduler = AsyncIOScheduler()

async def scheduled_scrape():
    """Background job that scrapes Blinkit periodically."""
    query = config.QUERY
    lat = config.LAT
    lon = config.LON
    try:
        pages = await client.fetch_pages(query=query, lat=lat, lon=lon)
        if pages:
            products = parser.parse_pages(pages)
            if products:
                store.save_run(query, products, http_status=200, lat=lat, lon=lon)
    except Exception as e:
        print(f"Scheduler Error: {e}")

async def scheduled_location_email(location_name: str, query: str = "honey"):
    """Background job that scrapes Blinkit for a specific location and emails the results."""
    try:
        coords = geo.get_coordinates(location_name)
        if not coords:
            print(f"Hourly Email Error: Could not resolve coordinates for {location_name}")
            return
            
        lat, lon = coords
        
        # Get previous products before saving the new ones
        previous_products = store.get_latest_run_products(query, lat=lat, lon=lon, offset=0)
        if previous_products is None:
            previous_products = []
            
        pages = await client.fetch_pages(query=query, lat=lat, lon=lon)
        if pages:
            products = parser.parse_pages(pages)
            if products:
                store.save_run(query, products, http_status=200, lat=lat, lon=lon)
                email_sender.send_report(latest=products, previous=previous_products, location_name=location_name)
                
    except Exception as e:
        print(f"Hourly Email Scheduler Error for {location_name}: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database schema on startup
    store.init_db()
    
    # Start scheduler
    scheduler.add_job(scheduled_scrape, 'interval', minutes=1)
    
    # Staggered location emails
    scheduler.add_job(scheduled_location_email, 'cron', minute=20, args=["Bangalore"])
    scheduler.add_job(scheduled_location_email, 'cron', minute=30, args=["Gurgaon"])
    scheduler.add_job(scheduled_location_email, 'cron', minute=40, args=["Mumbai"])
    
    scheduler.start()
    
    yield
    
    scheduler.shutdown()

app = FastAPI(
    title="Blinkit Scraper API",
    description="API to fetch the top 20 products and track rank/price changes.",
    version="1.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RankChange(BaseModel):
    product: Product
    old_rank: int
    new_rank: int

class PriceChange(BaseModel):
    product: Product
    old_price: int
    new_price: int

class DiffSummary(BaseModel):
    new_products: List[Product]
    dropped_products: List[Product]
    rank_changes: List[RankChange]
    price_changes: List[PriceChange]
    is_empty: bool

class SearchResponse(BaseModel):
    diff: Optional[DiffSummary]
    top_20: List[Product]

@app.get("/api/search", response_model=SearchResponse)
async def search_blinkit(
    query: str = config.QUERY, 
    location_name: Optional[str] = None,
    lat: str = config.LAT, 
    lon: str = config.LON
):
    """
    Scrape the top 20 results for the given query and location from Blinkit.
    Automatically saves the run to the database and returns diff tracking data.
    """
    if location_name:
        coords = geo.get_coordinates(location_name)
        if not coords:
            raise HTTPException(status_code=400, detail=f"Could not resolve coordinates for location: {location_name}")
        lat, lon = coords

    try:
        pages = await client.fetch_pages(query=query, lat=lat, lon=lon)
        
        if not pages:
            store.save_run(query, [], http_status=403, lat=lat, lon=lon)
            raise HTTPException(status_code=500, detail="Failed to fetch data from Blinkit")
            
        products = parser.parse_pages(pages)
        
        if not products:
            store.save_run(query, [], http_status=200, lat=lat, lon=lon)
            raise HTTPException(status_code=404, detail="No products found for the given query")
            
        # Tracker logic
        previous_products = store.get_latest_run_products(query, lat=lat, lon=lon)
        store.save_run(query, products, http_status=200, lat=lat, lon=lon)
        
        diff_summary = None
        if previous_products is not None:
            d = diff.compare(latest=products, previous=previous_products)
            
            # Format tuples into Pydantic models for JSON serialization
            rank_changes = [RankChange(product=p, old_rank=o, new_rank=n) for p, o, n in d.rank_changes]
            price_changes = [PriceChange(product=p, old_price=o, new_price=n) for p, o, n in d.price_changes]
            
            diff_summary = DiffSummary(
                new_products=d.new_products,
                dropped_products=d.dropped_products,
                rank_changes=rank_changes,
                price_changes=price_changes,
                is_empty=d.is_empty()
            )
            
        return SearchResponse(diff=diff_summary, top_20=products)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/latest", response_model=SearchResponse)
async def get_latest_data(
    query: str = config.QUERY, 
    location_name: Optional[str] = None,
    lat: str = config.LAT, 
    lon: str = config.LON
):
    """
    Fetch the latest DB snapshot without triggering a new scrape.
    """
    if location_name:
        coords = geo.get_coordinates(location_name)
        if not coords:
            raise HTTPException(status_code=400, detail=f"Could not resolve coordinates for location: {location_name}")
        lat, lon = coords

    products = store.get_latest_run_products(query, lat=lat, lon=lon, offset=0)
    if not products:
        raise HTTPException(status_code=404, detail="No products found in database")
        
    previous_products = store.get_latest_run_products(query, lat=lat, lon=lon, offset=1)
    
    diff_summary = None
    if previous_products is not None:
        d = diff.compare(latest=products, previous=previous_products)
        
        rank_changes = [RankChange(product=p, old_rank=o, new_rank=n) for p, o, n in d.rank_changes]
        price_changes = [PriceChange(product=p, old_price=o, new_price=n) for p, o, n in d.price_changes]
        
        diff_summary = DiffSummary(
            new_products=d.new_products,
            dropped_products=d.dropped_products,
            rank_changes=rank_changes,
            price_changes=price_changes,
            is_empty=d.is_empty()
        )
        
    return SearchResponse(diff=diff_summary, top_20=products)
