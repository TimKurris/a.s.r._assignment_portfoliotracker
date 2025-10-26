from dataclasses import dataclass, field
from typing import List, Optional

# Specifying input parameters
@dataclass
class Asset:
    ticker: str
    sector: str
    asset_class: str
    quantity: float
    purchase_price: float
    current_price: Optional[float] = field(default=None)

    @property
    def total_cost(self) -> float:
        return self.quantity * self.purchase_price
    
    @property
    def current_value(self) -> Optional[float]:
        if self.current_price is None:
            return None
        return self.quantity * self.current_price
    
    @property
    def unrealized_gain(self) -> Optional[float]:
        if self.current_value is None:
            return None
        return self.current_value - self.total_cost
    
    @property
    def return_pct(self) -> Optional[float]:
        if self.current_value is None:
            return None
        if self.total_cost == 0:
            return None
        return (self.current_value / self.total_cost - 1.0) * 100.0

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

    # Calculations for 'portfolio' screen
    def total_invested_value(self) -> float:
        return sum(a.total_cost for a in self._assets)
    
    def total_current_value(self) -> Optional[float]:
        values = [a.current_value for a in self._assets if a.current_value is not None]
        return sum(values) if values else None
    
    def total_unrealized_gain(self) -> Optional[float]:
        gains = [a.unrealized_gain for a in self._assets if a.unrealized_gain is not None]
        return sum(gains) if gains else None
    
    def total_return_pct(self) -> Optional[float]:
        invested = self.total_invested_value()
        current = self.total_current_value()
        if current is None or invested <= 0:
            return None
        return (current / invested - 1.0) * 100.0

    def update_current_prices(self, price_dict: dict[str, float]) -> None:
        for a in self._assets:
            if a.ticker in price_dict:
                a.current_price = price_dict[a.ticker]