from dataclasses import dataclass
from typing import List, Optional

# Specifying input parameters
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

# Structuring memory
class Portfolio:
    def __init__(self) -> None:
        self._assets: List[Asset] = []

    def list_assets(self) -> List[Asset]:
        return list(self._assets)

    def is_empty(self) -> bool:
        return len(self._assets) == 0

    def find_asset(self, ticker: str) -> Optional[Asset]:
        for a in self._assets:
            if a.ticker.lower() == ticker.lower():
                return a
        return None

    def add_asset(self, asset: Asset) -> None:
        self._assets.append(asset)

    # Updating calculations when asset position is increased
    def increase_position(self, ticker: str, quantity: float, new_price: float) -> bool:

        asset = self.find_asset(ticker)
        if asset is None:
            return False

        old_qty = asset.quantity
        old_price = asset.purchase_price
        total_cost = (old_qty * old_price) + (quantity * new_price)
        new_total_qty = old_qty + quantity

        asset.quantity = new_total_qty
        asset.purchase_price = total_cost / new_total_qty
        return True
