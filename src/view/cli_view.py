import re
from typing import Iterable, Sequence, Optional

from tabulate import tabulate
import matplotlib.pyplot as plt
import os
from datetime import datetime
import textwrap


class CLIView:
    # Design of the home screen
    def show_welcome(self):
        print("\nWelcome to the Portfolio Tracker!\n")

    def show_help(self):
        print(
            "Available commands:\n"
            "add_assets : Add a new asset or increase an existing position.\n"
            "portfolio  : Show your current portfolio.\n"
            "simulate   : Monte Carlo over 15 years (100,000 paths).\n"
            "weights    : Show portfolio weights by asset / asset class / sector.\n"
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

    # Rendering portfolio screen
    def render_portfolio_with_market(self, rows, summary):
        
        maxcolwidths = [  5,    18,   16,    12,     8,   12,     14,    12,    14,    12,   8 ]
        
        headers = [
            "Ticker", "Name", "Sector", "Asset Class", "Quantity", "Purchase Price", "Transaction Value", "Current Price", "Current Value", "Gain/Loss", "Return %"
        ]
        print("\nCurrent Portfolio (with market values):\n")
        print(tabulate(rows, headers=headers, tablefmt="fancy_grid", maxcolwidths=maxcolwidths))
        print()
    
        ti = summary.get("total_invested")
        tc = summary.get("total_current")
        tg = summary.get("total_gain")
        tr = summary.get("total_return_pct")

        print("Overall portfolio performance:")
        print(f"Total invested: {ti:,.2f}")
        if tc is None:
            print("Total current: N/A")
            print("Total gain/loss: N/A")
            print("Total return %: N/A")
        else:
            print(f"Current portfolio value: {tc:,.2f}")
            print(f"Total gain/loss: {tg:,.2f}")
            print(f"Total return (%): {tr:.2f}%")
        print()

    # Rendering tables for weights
    def render_weights_table(self, rows, title):
        print(f"\n{title}\n")
        headers = ["Category", "Value", "Weight"]
        print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))
        print()

    # Rendering the tables for the simulation outcomes
    def render_simulation_summary(self, terminal_stats: dict):
        p = terminal_stats["percentiles"]
        rows = [
            ["Start value - V0 (Current portfolio value)", f"{terminal_stats['v0']:,.2f}"],
            [f"Median @ {terminal_stats['horizon_years']}y (‘most typical’ outcome)", f"{p['p50']:,.2f}"],
            ["5th percentile (pessimistic outcome)",  f"{p['p5']:,.2f}"],
            ["25th percentile (lower-middle outcome)", f"{p['p25']:,.2f}"],
            ["75th percentile (upper-middle outcome)", f"{p['p75']:,.2f}"],
            ["95th percentile (optimistic outcome)", f"{p['p95']:,.2f}"],
            ["Expected (mean) terminal value (mathematical average)", f"{terminal_stats['expected']:,.2f}"],
            ["Prob. terminal value < V0 (prob. portfolio loses value)", f"{100*terminal_stats['prob_loss']:.2f}%"],
            ["Simulated paths", f"{terminal_stats['n_paths']:,}"],
        ]
        print("\nSimulation summary:\n")
        print(tabulate(rows, headers=["Metric", "Value"], tablefmt="fancy_grid"))
        print()
    
    def render_simulation_assumptions(self, assumptions: dict):
        rows = [
            ["History period", assumptions["history_period"]],
            ["Observations (daily)", f'{assumptions["n_obs"]:,}'],
            ["μ (annual) from data", f'{assumptions["mu_raw"]:.4f}'],
            ["σ (annual) from data", f'{assumptions["sigma_raw"]:.4f}'],
            ["Scenario μ scale", f'{assumptions["mu_scale"]:.2f}'],
            ["Scenario σ scale", f'{assumptions["sigma_scale"]:.2f}'],
            ["μ used (after scale)", f'{assumptions["mu_used"]:.4f}'],
            ["σ used (after scale)", f'{assumptions["sigma_used"]:.4f}'],
        ]
        print("\nSimulation assumptions:\n")
        print(tabulate(rows, headers=["Parameter", "Value"], tablefmt="fancy_grid"))
        print()

    # Rendering the simulation chart
    def render_simulation_fanchart(self, years, bands, out_path: str):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)

        plt.figure()
        
        plt.fill_between(years, bands["p5"],  bands["p95"], alpha=0.2, label="5–95% range")
        plt.fill_between(years, bands["p25"], bands["p75"], alpha=0.3, label="25–75% range")
        
        plt.plot(years, bands["p50"], label="Median")
        plt.title("Portfolio value — Monte Carlo fan chart")
        plt.xlabel("Year")
        plt.ylabel("Value")
        plt.legend()
        plt.tight_layout()
        plt.savefig(out_path)
        plt.close()
        print(f"Fan chart saved to: {out_path}")