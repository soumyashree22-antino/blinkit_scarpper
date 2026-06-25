from typing import List, Dict, Any, Optional
from dataclasses import dataclass

import config

@dataclass
class Product:
    rank: int
    product_id: str
    name: str
    variant: str
    price: int
    mrp: int
    discount_text: str
    in_stock: int
    merchant_id: str
    merchant_type: str
    eta_text: str
    image_url: str

def parse_pages(pages: List[Dict[Any, Any]]) -> List[Product]:
    """
    Parse a list of raw JSON pages into an ordered list of Products.
    Filters by widget_type and truncates to config.TOP_N.
    """
    products = []
    current_rank = 1
    
    for page in pages:
        snippets = page.get("response", {}).get("snippets", [])
        for snip in snippets:
            if snip.get("widget_type") != "product_card_snippet_type_2":
                continue
                
            data = snip.get("data", {})
            
            product_id = data.get("identity", {}).get("id", "")
            name = data.get("name", {}).get("text", "").replace("\r", "").replace("\n", " ").strip()
            variant = data.get("variant", {}).get("text", "").replace("\r", "").replace("\n", " ").strip()
            
            # Fetch price and mrp from cart_item if possible
            atc = data.get("atc_action", {}).get("add_to_cart", {}).get("cart_item", {})
            price = atc.get("price", 0)
            mrp = atc.get("mrp", 0)
            merchant_id = str(atc.get("merchant_id", data.get("merchant_id", "")))
            
            # Fallback for price if cart_item is missing
            if not price and "normal_price" in data:
                price_str = data["normal_price"].get("text", "").replace("₹", "").strip()
                price = int(price_str) if price_str.isdigit() else 0
            if not mrp and "mrp" in data:
                mrp_str = data["mrp"].get("text", "").replace("₹", "").strip()
                mrp = int(mrp_str) if mrp_str.isdigit() else price
                
            # Offer text
            discount_text = data.get("offer_tag", {}).get("title", {}).get("text", "").replace("\n", " ").strip()
            
            inventory = data.get("inventory", 0)
            in_stock = 1 if inventory > 0 else 0
            
            merchant_type = data.get("merchant_type", "")
            eta_text = data.get("eta_tag", {}).get("title", {}).get("text", "")
            
            image_url = data.get("image", {}).get("url", "")
            
            p = Product(
                rank=current_rank,
                product_id=product_id,
                name=name,
                variant=variant,
                price=price,
                mrp=mrp,
                discount_text=discount_text,
                in_stock=in_stock,
                merchant_id=merchant_id,
                merchant_type=merchant_type,
                eta_text=eta_text,
                image_url=image_url
            )
            products.append(p)
            current_rank += 1
            
            if len(products) >= config.TOP_N:
                return products
                
    return products
