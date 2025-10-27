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

    # General method to fetch the latest prices and company name
    def refresh_market(self) -> dict[str, str]:
        
        import yfinance as yf
        price_dict: dict[str, float] = {}
        name_dict: dict[str, str] = {}

        for a in self._assets:
            t = a.ticker
            try:
                hist = yf.Ticker(t).history(period="1d")
                if not hist.empty:
                    price_dict[t] = float(hist["Close"].iloc[-1])
            except Exception:
                pass
                
            try:    
                info = yf.Ticker(t).get_info()
                name = info.get("shortName") or info.get("longName") or t
            except Exception:
                name = t
            name_dict[t] = name

        self.update_current_prices(price_dict)
        return name_dict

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


    def get_current_price_df(self, ticker: str):
        import yfinance as yf
        import pandas as pd

        try:
            hist = yf.Ticker(ticker).history(period="1d")
        except Exception as e:
            raise RuntimeError(f"yfinance error: {e}")
        
        if hist is None or hist.empty or "Close" not in hist:
            raise RuntimeError("No price data returned.")
        
        last_close = float(hist["Close"].iloc[-1])
        df = pd.DataFrame({"Close": [last_close]}, index=[hist.index[-1]])
        return df

    def get_history_df(self, ticker: str, period: str = "1mo", interval: str = "1d"):
        import yfinance as yf

        try:
            df = yf.Ticker(ticker).history(period=period, interval=interval)
        except Exception as e:
            raise RuntimeError(f"yfinance error: {e}")

        if df is None or df.empty or "Close" not in df:
            raise RuntimeError(f"No historical data for {ticker} (period={period}, interval={interval}).")

        # Ensure only Close is passed down to the View (cleaner MVC boundary)
        return df[["Close"]]


    def get_timeseries(self, tickers: list[str], period: str = "1y", interval: str = "1d", normalize: bool = False,):

        import yfinance as yf
        import pandas as pd
        import numpy as np

        series_list = []
        valid = []

        for t in tickers:
            try:
                df = yf.Ticker(t).history(period=period, interval=interval, auto_adjust=True)
            except Exception:
                continue
            if df is None or df.empty or "Close" not in df:
                continue
            s = df["Close"].rename(t)
            series_list.append(s)
            valid.append(t)
        
        if not series_list:
            raise RuntimeError("No data retrieved for the provided tickers.")
        
        combined = series_list[0].to_frame()
        for s in series_list[1:]:
            combined = combined.join(s, how="outer")

        combined = combined.sort_index()
        combined = combined.ffill() 
        combined = combined.dropna(how="all") 
        combined = combined.loc[:, combined.notna().any()]

        if normalize:
            for col in combined.columns:
                first_valid = combined[col].first_valid_index()
                if first_valid is not None:
                    base = combined.at[first_valid, col]
                    if np.isfinite(base) and base != 0:
                        combined[col] = (combined[col] / base) * 100.0

        return combined, valid


    def group_weights(self, group_by: str = "asset", use_current: bool = True):
        
        def _val(a):
            if use_current:
                return a.current_value if a.current_value is not None else a.total_cost
            return a.total_cost

        def _key(a):
            if group_by == "asset":
                return a.ticker
            elif group_by == "asset_class":
                return a.asset_class
            elif group_by == "sector":
                return a.sector
            else:
                raise ValueError("group_by must be one of: 'asset', 'asset_class', 'sector'.")
        
        totals: dict[str, float] = {}
        for a in self._assets:
            k = _key(a)
            v = _val(a)
            totals[k] = totals.get(k, 0.0) + (v if v is not None else 0.0)
        
        grand_total = float(sum(totals.values()))
        if grand_total <= 0:
            return [], 0.0
        
        rows = []
        for k, v in totals.items():
            w = (v / grand_total) * 100.0
            rows.append((k, v, w))
        
        rows.sort(key=lambda t: t[1], reverse=True)
        return rows, grand_total

    # Staticmethod to make sure that loockback_history fetches the selected data
    @staticmethod
    def _fetch_prices(ticker: str, history_period: str):
        import yfinance as yf
        import pandas as pd

        if history_period == "max":
            df = yf.Ticker(ticker).history(period="max", interval="1d", auto_adjust=True)
        else:
            df = yf.Ticker(ticker).history(period=history_period, interval="1d", auto_adjust=True)

        if df is None or df.empty:
            return None

        df = df.dropna(subset=["Close"])
        df = df.loc[~df.index.duplicated(keep="first")]
        return df
    
    # Method that runs the simulation
    def simulate_future(self, years: int = 15, paths: int = 100_000, history_period: str = "5y", mu_scale: float = 1.0, sigma_scale: float = 1.0,):
        import numpy as np
        import pandas as pd
        import yfinance as yf

        if self.is_empty():
            raise ValueError("Portfolio is empty.")
        
        tickers = [a.ticker for a in self._assets]
        values = np.array(
            [(a.current_value if a.current_value is not None else a.total_cost) for a in self._assets],
            dtype=float
        )
        V0 = float(values.sum())
        if V0 <= 0:
            raise ValueError("Total portfolio value is zero; cannot simulate.")
        
        weights = values / V0

        series_list = []
        for t in tickers:
            df = self._fetch_prices(t, history_period) 
            if df is not None and not df.empty:
                series_list.append(df["Close"].rename(t))

        if not series_list:
            raise RuntimeError("No historical data retrieved for simulation.")

        
        prices = pd.concat(series_list, axis=1)

        lookback_days = {"1y": 252, "3y": 756, "5y": 1260, "10y": 2520}
        if history_period in lookback_days:
            needed = lookback_days[history_period] + 1
            prices = prices.tail(needed)

        prices = prices.dropna(how="all")

        prices = prices.sort_index()
        prices = prices.ffill()
        prices = prices.dropna(how="any")

        log_rets = np.log(prices / prices.shift(1)).dropna(how="any")
        if log_rets.empty or log_rets.shape[0] < 60:
            raise RuntimeError("Not enough data to estimate portfolio returns.")
        
        aligned_w = np.array([weights[tickers.index(col)] for col in log_rets.columns], dtype=float)
        port_log_daily = (log_rets * aligned_w).sum(axis=1)

        TRADING_DAYS = 252.0
        mu_raw = float(port_log_daily.mean() * TRADING_DAYS)
        sigma_raw = float(port_log_daily.std(ddof=1) * np.sqrt(TRADING_DAYS))

        mu = mu_raw * mu_scale
        sigma = sigma_raw * sigma_scale

        Z = np.random.normal(size=(paths, years))
        drift = (mu -0.5 * sigma * sigma)
        shock = sigma
        increments = np.exp(drift + shock * Z)

        paths_mat = np.empty((paths, years + 1), dtype=float)
        paths_mat[:, 0] = V0
        paths_mat[:, 1:] = V0 * np.cumprod(increments, axis=1)

        years_axis = list(range(0, years + 1))
        p5  = np.percentile(paths_mat, 5,  axis=0)
        p25 = np.percentile(paths_mat, 25, axis=0)
        p50 = np.percentile(paths_mat, 50, axis=0)
        p75 = np.percentile(paths_mat, 75, axis=0)
        p95 = np.percentile(paths_mat, 95, axis=0)

        terminal = paths_mat[:, -1]
        summary = {
            "v0": V0,
            "expected": float(terminal.mean()),
            "prob_loss": float((terminal < V0).mean()),
            "percentiles": {
                "p5":  float(np.percentile(terminal, 5)),
                "p25": float(np.percentile(terminal, 25)),
                "p50": float(np.percentile(terminal, 50)),
                "p75": float(np.percentile(terminal, 75)),
                "p95": float(np.percentile(terminal, 95)),
            },
            "years": years_axis,
            "bands": {"p5": p5, "p25": p25, "p50": p50, "p75": p75, "p95": p95},

            "assumptions": {
                "history_period": history_period,
                "n_obs": int(len(port_log_daily)),
                "mu_raw": mu_raw,
                "sigma_raw": sigma_raw,
                "mu_used": mu,
                "sigma_used": sigma,
                "mu_scale": mu_scale,
                "sigma_scale": sigma_scale,
            },
        }
        return summary
