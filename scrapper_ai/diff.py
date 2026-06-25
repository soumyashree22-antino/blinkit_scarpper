from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

from parser import Product

@dataclass
class DiffResult:
    new_products: List[Product]
    dropped_products: List[Product]
    rank_changes: List[Tuple[Product, int, int]]  # (Product, old_rank, new_rank)
    price_changes: List[Tuple[Product, int, int]] # (Product, old_price, new_price)
    
    def is_empty(self) -> bool:
        return not (self.new_products or self.dropped_products or self.rank_changes or self.price_changes)

def compare(latest: List[Product], previous: List[Product]) -> DiffResult:
    """
    Compare the latest run against the previous run.
    """
    latest_dict = {p.product_id: p for p in latest}
    prev_dict = {p.product_id: p for p in previous}
    
    new_products = []
    dropped_products = []
    rank_changes = []
    price_changes = []
    
    for pid, p in latest_dict.items():
        if pid not in prev_dict:
            new_products.append(p)
        else:
            old_p = prev_dict[pid]
            if old_p.rank != p.rank:
                rank_changes.append((p, old_p.rank, p.rank))
            if old_p.price != p.price:
                price_changes.append((p, old_p.price, p.price))
                
    for pid, old_p in prev_dict.items():
        if pid not in latest_dict:
            dropped_products.append(old_p)
            
    return DiffResult(
        new_products=new_products,
        dropped_products=dropped_products,
        rank_changes=rank_changes,
        price_changes=price_changes
    )

def format_diff(diff: DiffResult) -> str:
    """
    Format a diff result into a human-readable string.
    """
    if diff.is_empty():
        return "No changes since the previous run."
        
    lines = []
    
    if diff.new_products:
        lines.append("🟢 New Products:")
        for p in diff.new_products:
            lines.append(f"  - [Rank {p.rank}] {p.name} ({p.variant}) - ₹{p.price}")
            
    if diff.dropped_products:
        lines.append("🔴 Dropped Products:")
        for p in diff.dropped_products:
            lines.append(f"  - [Old Rank {p.rank}] {p.name} ({p.variant})")
            
    if diff.rank_changes:
        lines.append("↕️ Rank Changes:")
        # Sort by new rank
        for p, old, new in sorted(diff.rank_changes, key=lambda x: x[2]):
            arrow = "⬆️" if new < old else "⬇️"
            lines.append(f"  - {arrow} {p.name}: {old} -> {new}")
            
    if diff.price_changes:
        lines.append("💰 Price Changes:")
        for p, old, new in diff.price_changes:
            arrow = "📉" if new < old else "📈"
            lines.append(f"  - {arrow} {p.name}: ₹{old} -> ₹{new}")
            
    return "\n".join(lines)
