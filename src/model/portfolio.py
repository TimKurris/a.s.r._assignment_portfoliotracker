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