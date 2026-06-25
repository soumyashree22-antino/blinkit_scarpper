import os
import sqlite3
import pytest

from scrapper_ai import store
from scrapper_ai.parser import Product

def create_product(pid: str, rank: int, price: int) -> Product:
    return Product(
        rank=rank, product_id=pid, name=f"P{pid}", variant="1g", 
        price=price, mrp=price+10, discount_text="", in_stock=1, 
        merchant_id="1", merchant_type="exp", eta_text="now", image_url=""
    )

def test_store_roundtrip(tmp_path):
    db_path = os.path.join(tmp_path, "test.db")
    
    # Init DB implicitly on first save
    products = [
        create_product("1", 1, 100),
        create_product("2", 2, 200)
    ]
    
    # Save first run
    run_id_1 = store.save_run("honey", products, 200, db_path=db_path)
    
    # Read latest
    latest = store.get_latest_run_products("honey", offset=0, db_path=db_path)
    assert latest is not None
    assert len(latest) == 2
    assert latest[0].product_id == "1"
    
    # Read previous (offset=1) should be None
    prev = store.get_latest_run_products("honey", offset=1, db_path=db_path)
    assert prev is None
    
    # Save second run
    products2 = [
        create_product("3", 1, 300)
    ]
    run_id_2 = store.save_run("honey", products2, 200, db_path=db_path)
    
    # Read latest (should be second run)
    latest2 = store.get_latest_run_products("honey", offset=0, db_path=db_path)
    assert latest2 is not None
    assert len(latest2) == 1
    assert latest2[0].product_id == "3"
    
    # Read previous (should be first run)
    prev2 = store.get_latest_run_products("honey", offset=1, db_path=db_path)
    assert prev2 is not None
    assert len(prev2) == 2
    assert prev2[0].product_id == "1"
