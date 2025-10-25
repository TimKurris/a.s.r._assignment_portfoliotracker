from dataclasses import dataclass, field
from typing import List

# Defining the form of each input
@dataclass
class Asset:
    ticker: str
    sector: str
    asset_class: str
    quantity: float
    purchase_price: float

    @property
    def total_cost(self) -> float:
        return self.quantity * self.purchase_price


# Initiating the memory of the portfolio
class Portfolio:
    def __init__(self) -> None:
        self._assets: List[Asset] = []
    
    def add_asset(self, asset: Asset) -> None:
        self._assets.append(asset)

    def list_assets(self) -> List[Asset]:
        return list(self._assets)
    
    def is_empty(self) -> bool:
        return len(self._assets) == 0
    
    def find_asset(self, ticker: str) -> Asset | None:
        for a in self._assets:
            if a.ticker.lower() == ticker.lower():
                return a
        return None
    
    def increase_position(self, ticker: str, quantity: float, new_price: float) -> bool:
        asset = self.find_asset(ticker)
        if asset is None:
            return False
        
        old_qty = asset.quantity
        old_price = asset.purchase_price

        total_cost = (old_qty * old_price) + (quantity * new_price)
        new_total_qty = old_qty + quantity
        asset.purchase_price = total_cost / new_total_qty
        asset.quantity = new_total_qty

        return True