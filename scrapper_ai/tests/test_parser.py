import json
import os
import pytest

from scrapper_ai import config
from scrapper_ai import parser

def test_parser_extracts_fields():
    # Setup
    fixture_path = os.path.join(os.path.dirname(__file__), "fixtures", "honey_page0.json")
    with open(fixture_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    pages = [data]
    
    # Act
    products = parser.parse_pages(pages)
    
    # Assert
    # We know the fixture has at least 14 product_card_snippet_type_2 widgets
    assert len(products) > 0
    
    # Validate the first product
    p1 = products[0]
    assert p1.rank == 1
    assert p1.product_id == "484813"
    assert "Saffola Pure Honey Active" in p1.name
    assert p1.variant == "2 x 350 g"
    assert p1.price == 253
    assert p1.mrp == 460
    assert "45% OFF" in p1.discount_text
    assert p1.in_stock == 1
    assert p1.merchant_id == "31719"
    assert p1.merchant_type == "express"
    assert p1.eta_text == "earliest"
    assert "ac2ff80e" in p1.image_url
    
    # Ensure ranks are sequential
    for i, p in enumerate(products):
        assert p.rank == i + 1

def test_parser_truncates_to_top_n(monkeypatch):
    # Set TOP_N to a small number
    monkeypatch.setattr(config, "TOP_N", 2)
    
    fixture_path = os.path.join(os.path.dirname(__file__), "fixtures", "honey_page0.json")
    with open(fixture_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    pages = [data]
    products = parser.parse_pages(pages)
    
    assert len(products) == 2
