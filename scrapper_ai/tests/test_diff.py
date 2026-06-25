import pytest
from scrapper_ai import diff
from scrapper_ai.parser import Product

def create_product(pid: str, rank: int, price: int) -> Product:
    return Product(
        rank=rank, product_id=pid, name=f"P{pid}", variant="1g", 
        price=price, mrp=price+10, discount_text="", in_stock=1, 
        merchant_id="1", merchant_type="exp", eta_text="now", image_url=""
    )

def test_diff_baseline():
    latest = [create_product("1", 1, 100)]
    d = diff.compare(latest, [])
    
    assert len(d.new_products) == 1
    assert len(d.dropped_products) == 0
    assert len(d.rank_changes) == 0
    assert len(d.price_changes) == 0
    assert d.new_products[0].product_id == "1"

def test_diff_changes():
    # Previous:
    # 1: P1, Rank 1, Price 100
    # 2: P2, Rank 2, Price 200
    # 3: P3, Rank 3, Price 300
    previous = [
        create_product("1", 1, 100),
        create_product("2", 2, 200),
        create_product("3", 3, 300)
    ]
    
    # Latest:
    # 2: P2, Rank 1, Price 200  (Rank changed)
    # 3: P3, Rank 2, Price 250  (Rank and Price changed)
    # 4: P4, Rank 3, Price 400  (New)
    # P1 is Dropped
    latest = [
        create_product("2", 1, 200),
        create_product("3", 2, 250),
        create_product("4", 3, 400)
    ]
    
    d = diff.compare(latest, previous)
    
    # New
    assert len(d.new_products) == 1
    assert d.new_products[0].product_id == "4"
    
    # Dropped
    assert len(d.dropped_products) == 1
    assert d.dropped_products[0].product_id == "1"
    
    # Rank Changes: P2 (2->1), P3 (3->2)
    assert len(d.rank_changes) == 2
    
    # Price Changes: P3 (300->250)
    assert len(d.price_changes) == 1
    assert d.price_changes[0][0].product_id == "3"
    assert d.price_changes[0][1] == 300
    assert d.price_changes[0][2] == 250
