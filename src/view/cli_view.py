import re
from typing import Iterable, Sequence, Optional

from tabulate import tabulate
import matplotlib.pyplot as plt
import os
from datetime import datetime


class CLIView:
    # Design of the home screen
    def show_welcome(self):
        print("\nWelcome to the Portfolio Tracker!\n")

    def show_help(self):
        print(
            "Available commands:\n"
            "add_assets : Add a new asset or increase an existing position.\n"
            "portfolio  : Show your current portfolio.\n"
            "price      : Show the current or historical price for a ticker.\n"
            "chart      : Save a price chart (one or more tickers).\n"
            "help       : Overview of available commands.\n"
            "quit/exit  : Close the app.\n"
        )

    # Setting up follow-up action after user input including potential error message
    def prompt(self) -> str:
        return input("> ").strip()

    def show_error(self, message: str):
        print(message)

    def show_info(self, message: str):
        print(message)

    # Making sure that input for certain values is not solely numerical
    def ask_non_numeric_text(self, label: str, normalize=None) -> str:
        numeric_like = re.compile(r"^\s*[+-]?(\d+([.,]\d+)?|[.,]\d+)\s*$")
        while True:
            value = input(f"{label}: ").strip()
            if value.lower() == "cancel":
                return "__CANCEL__"
            if not value:
                self.show_error("Please enter a value or type 'cancel' to go back to the home screen.")
                continue
            if numeric_like.match(value):
                self.show_error("This cannot be a standalone number. Please enter text or type 'cancel'.")
                continue
            return normalize(value) if normalize else value

    # Making sure that input for certain values is positive
    def ask_positive_float(self, label: str):
        while True:
            raw = input(f"{label}: ").strip()
            if raw.lower() == "cancel":
                return "__CANCEL__"
            try:
                val = float(raw)
                if val <= 0:
                    raise ValueError
                return val
            except ValueError:
                self.show_error("Please enter a positive number or type 'cancel'.")

    # Confirmation that asset is added
    def show_added_asset(self, asset):
        print(
            f"\nAdded: {asset.ticker} | Sector: {asset.sector} | Class: {asset.asset_class} | "
            f"Quantity: {asset.quantity} | Purchase Price: {asset.purchase_price}\n"
        )

    # Rendering the portfolio table
    def render_portfolio_table(self, assets: Iterable):
        assets = list(assets)
        if not assets:
            print("Your portfolio is empty. Use 'add_assets' to add positions.")
            return

        rows = []
        for a in assets:
            rows.append([
                a.ticker,
                a.sector,
                a.asset_class,
                a.quantity,
                f"{a.purchase_price:.2f}",
                f"{a.total_cost:.2f}",
            ])
        headers = ["Ticker", "Sector", "Asset Class", "Quantity", "Purchase Price", "Total Cost"]
        print("\nCurrent Portfolio:\n")
        print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))
        print()

    # Rendering tables for the price of assets
    def render_price_table(self, df, ticker: str, *, period: Optional[str] = None):
        if df is None or getattr(df, "empty", True):
            print("No price data to display.")
            return
        out = df.reset_index().copy()
        if "Close" in out.columns:
            out["Close"] = out["Close"].map(lambda x: f"{x:.2f}")
        title = f"Historical Prices — {ticker} (period = {period})" if period else f"Current Price — {ticker}"
        print(f"\n{title}\n")
        print(tabulate(out, headers="keys", tablefmt="fancy_grid", showindex=False))
        print()

    # Rendering price charts
    def render_prices_chart(
        self,
        combined_df,        
        tickers: Sequence[str],
        period: str,
        interval: str,
        normalized: bool
    ) -> str:
        
        os.makedirs("out/charts", exist_ok=True)
        slug = "_".join(tickers)
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        suffix = "_normalized" if normalized else ""
        out_path = os.path.join("out", "charts", f"{slug}_{period}_{interval}{suffix}_{ts}.png")

        plt.figure()
        for t in tickers:
            if t in combined_df.columns:
                plt.plot(combined_df.index, combined_df[t], label=t)
        title_suffix = " (normalized to 100)" if normalized else ""
        plt.title(f"Prices ({period}, {interval}){title_suffix}")
        plt.xlabel("Date")
        plt.ylabel("Normalized Value" if normalized else "Price")
        plt.legend()
        plt.tight_layout()
        plt.savefig(out_path)
        plt.close()
        print(f"Chart saved to: {out_path}")
        return out_path

    
