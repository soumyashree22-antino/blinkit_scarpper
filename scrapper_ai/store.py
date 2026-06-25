import sqlite3
import datetime
from typing import List, Optional
import os

import config
from parser import Product

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  run_id        INTEGER PRIMARY KEY AUTOINCREMENT,
  query         TEXT NOT NULL,
  ts_utc        TEXT NOT NULL,
  http_status   INTEGER NOT NULL,
  num_products  INTEGER NOT NULL,
  lat           TEXT,
  lon           TEXT
);

CREATE TABLE IF NOT EXISTS products (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id        INTEGER NOT NULL REFERENCES runs(run_id),
  rank          INTEGER NOT NULL,
  product_id    TEXT,
  name          TEXT,
  variant       TEXT,
  price         INTEGER,
  mrp           INTEGER,
  discount_text TEXT,
  in_stock      INTEGER,
  merchant_id   TEXT,
  merchant_type TEXT,
  eta_text      TEXT,
  image_url     TEXT
);

CREATE INDEX IF NOT EXISTS idx_products_run ON products(run_id);
CREATE INDEX IF NOT EXISTS idx_runs_query_ts ON runs(query, ts_utc);
"""

def init_db(db_path: str = config.DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        # We catch exceptions for the schema because if runs already exists without lat/lon,
        # it won't be recreated by IF NOT EXISTS, and we will add columns below.
        conn.executescript(SCHEMA)
        
        # Migration for existing DBs
        try:
            conn.execute("ALTER TABLE runs ADD COLUMN lat TEXT")
            conn.execute("ALTER TABLE runs ADD COLUMN lon TEXT")
            # Update older rows to default config lat/lon
            conn.execute("UPDATE runs SET lat = ?, lon = ? WHERE lat IS NULL", (config.LAT, config.LON))
        except sqlite3.OperationalError:
            # Columns already exist
            pass
            
        # Create index after columns are guaranteed to exist
        conn.execute("CREATE INDEX IF NOT EXISTS idx_runs_lat_lon ON runs(lat, lon)")

def save_run(query: str, products: List[Product], http_status: int, lat: str = config.LAT, lon: str = config.LON, db_path: str = config.DB_PATH) -> int:
    """
    Saves a run and its products to the DB.
    Returns the run_id.
    """
    init_db(db_path)
    
    ts_utc = datetime.datetime.utcnow().isoformat() + "Z"
    num_products = len(products)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO runs (query, ts_utc, http_status, num_products, lat, lon) VALUES (?, ?, ?, ?, ?, ?)",
            (query, ts_utc, http_status, num_products, lat, lon)
        )
        run_id = cursor.lastrowid
        
        if products:
            product_data = [
                (
                    run_id, p.rank, p.product_id, p.name, p.variant,
                    p.price, p.mrp, p.discount_text, p.in_stock,
                    p.merchant_id, p.merchant_type, p.eta_text, p.image_url
                )
                for p in products
            ]
            cursor.executemany(
                """INSERT INTO products (
                    run_id, rank, product_id, name, variant, 
                    price, mrp, discount_text, in_stock, 
                    merchant_id, merchant_type, eta_text, image_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                product_data
            )
            
        return run_id

def get_latest_run_products(query: str, lat: str = config.LAT, lon: str = config.LON, offset: int = 0, db_path: str = config.DB_PATH) -> Optional[List[Product]]:
    """
    Get products from the latest successful run for a specific query and location.
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT run_id FROM runs WHERE query = ? AND lat = ? AND lon = ? AND http_status = 200 ORDER BY ts_utc DESC LIMIT 1 OFFSET ?",
            (query, lat, lon, offset)
        )
        row = cursor.fetchone()
        if not row:
            return None
            
        run_id = row[0]
        
        cursor.execute(
            """SELECT rank, product_id, name, variant, price, mrp, discount_text, 
                      in_stock, merchant_id, merchant_type, eta_text, image_url 
               FROM products WHERE run_id = ? ORDER BY rank ASC""",
            (run_id,)
        )
        
        products = []
        for p_row in cursor.fetchall():
            products.append(Product(*p_row))
            
        return products
