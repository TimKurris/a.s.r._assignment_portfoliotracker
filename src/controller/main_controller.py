# Controller orchestrates flows and calls View for rendering and Model for data.
from src.view.cli_view import CLIView
from src.model.portfolio import Portfolio, Asset

class MainController:
    def __init__(self):
        self.view = CLIView()
        self._running = True
        self.portfolio = Portfolio()
    
    # Configuration of home screen
    def run(self):
        self._go_home()

        while self._running:
            try:
                line = self.view.prompt()
            except (EOFError, KeyboardInterrupt):
                self.view.show_info("\nGoodbye!")
                break

            if not line:
                continue

            cmd = line.lower()
            if cmd in ("quit", "exit"):
                self.view.show_info("Goodbye!")
                self._running = False
            elif cmd == "help":
                self.view.show_help()
            elif cmd == "add_assets":
                self._handle_add()
            elif cmd == "portfolio":
                self._handle_portfolio()
            elif cmd == "price":
                self._handle_price()
            elif cmd == "chart":
                self._handle_chart()
            else:
                self.view.show_error("Unknown command. Type 'help' to see the available commands.")

    # Combining elements of home screen
    def _go_home(self):
        self.view.show_welcome()
        self.view.show_help()

    # Defining 'add_assets' screen with two options for the user: 'new_aset' or 'increase_position'.
    def _handle_add(self):
        self.view.show_info("Would you like to add a new asset or increase an existing position?")
        self.view.show_info("Type 'new_asset' or 'increase_position'.\n")
        self.view.show_info("You can type 'cancel' at any point to return to the home screen.")

        choice = input("> ").strip().lower()
        if choice == "cancel":
            self.view.show_info("Addition canceled.")
            self._go_home()
            return
        
        if choice == "new_asset":
            self._handle_new_asset()
        elif choice == "increase_position":
            self._handle_increase_position()
        else:
            self.view.show_error("Unknown choice. Please type either 'new_asset' or 'increase_position'.\n")
            self._handle_add()

    # Setting up the follow-up questions after selecting the 'new_asset' command.
    def _handle_new_asset(self):
        self.view.show_info("Adding a new asset. You can type 'cancel' at any point to go back to the home screen.\n")

        ticker = self.view.ask_non_numeric_text("Ticker (e.g., AAPL, MSFT)", normalize=str.upper)
        if ticker == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
            self._go_home()
            return
        
        if self.portfolio.find_asset(ticker):
            self.view.show_error(f"{ticker} already exists in the portfolio. Use 'increase_position' instead.")
            self._go_home()
            return

        sector = self.view.ask_non_numeric_text("Sector (e.g., Technology, Healthcare)", normalize=str.title)
        if sector == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
            self._go_home()
            return
        
        asset_class = self.view.ask_non_numeric_text("Asset class (e.g., Equity, Bond, Cash, ETF)", normalize=str.title)
        if asset_class == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
            self._go_home()
            return
        
        quantity = self.view.ask_positive_float("Quantity (must be > 0)")
        if quantity == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
            self._go_home()
            return
        
        purchase_price = self.view.ask_positive_float("Purchase price per unit (must be > 0)")
        if purchase_price == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
            self._go_home()
            return

        # Making sure the information is corectly stored
        asset = Asset(
            ticker=ticker,
            sector=sector,
            asset_class=asset_class,
            quantity=quantity,
            purchase_price=purchase_price,
        )
        self.portfolio.add_asset(asset)
        self.view.show_added_asset(asset)
        self._go_home()

    # Setting up the follow-up questions after selecting the 'increase_position' command.
    def _handle_increase_position(self):
        self.view.show_info("Increasing an existing position. You can type 'cancel' at any point to go back to the home screen.\n")

        ticker = self.view.ask_non_numeric_text("Ticker (existing asset ticker)", normalize=str.upper)
        if ticker == "__CANCEL__":
            self.view.show_info("Operation canceled.")
            self._go_home()
            return
        
        asset = self.portfolio.find_asset(ticker)
        if asset is None:
            self.view.show_error(f"{ticker} is not in your portfolio. Use 'new_asset' to add it first.\n")
            self._handle_add()
            return
        
        quantity = self.view.ask_positive_float("Additional quantity bought")
        if quantity == "__CANCEL__":
            self.view.show_info("Operation canceled.")
            self._go_home()
            return
        
        purchase_price = self.view.ask_positive_float("Purchase price per unit")
        if purchase_price == "__CANCEL__":
            self.view.show_info("Operation canceled.")
            self._go_home()
            return
        
        self.portfolio.increase_position(ticker, quantity, purchase_price)
        self.view.show_info(f"\nUpdated position for {ticker}:")
        self.view.show_info(f"New quantity: {asset.quantity:.2f}, Weighted average price: {asset.purchase_price:.2f}")
        self._go_home()

    # Defining the 'portfolio' screen
    def _handle_portfolio(self):
        assets = self.portfolio.list_assets()
        self.view.render_portfolio_table(assets)
        self._go_home()

    # Defining the 'price' screen
    def _handle_price(self):
        self.view.show_info("Price viewer. Type 'cancel' to return to home screen.\n")
        ticker = self.view.ask_non_numeric_text("Ticker (e.g., AAPL)", normalize=str.upper)
        if ticker == "__CANCEL__":
            self._go_home()
            return
    
        mode = input("'current' or 'historical': ").strip().lower()
        if mode == "cancel":
            self._go_home()
            return
        
        import yfinance as yf
        import pandas as pd

        if mode in ("", "current"):
            try:
                data = yf.Ticker(ticker).history(period="1d")
                if data.empty:
                    self.view.show_error(f"No price data for {ticker}.")
                    return
                last_close = float(data["Close"].iloc[-1])
                df_cur = pd.DataFrame({"Date": [data.index[-1]], "Close": [last_close]}).set_index("Date")
                self.view.render_price_table(df_cur, ticker)
                self._go_home()
                return
            except Exception as e:
                self.view.show_error(f"Failed to fetch price for {ticker}: {e}")
                return
    
        elif mode == "historical":
            period = input("Period (e.g., 1mo, 3mo, 6mo, 1y, 5y, max (default is '1mo')): ").strip() or "1mo"
            if period.lower() == "cancel":
                self._go_home()
                return
            
            try:
                df = yf.Ticker(ticker).history(period=period)
                if df.empty:
                    self.view.show_error(f"No historical data for {ticker} (period={period}).")
                    return
            except Exception as e:
                self.view.show_error(f"Failed to fetch history for {ticker}: {e}")
                return
            
            self.view.render_price_table(df[["Close"]], ticker, period=period)
            self._go_home()
            return
            
        else:
            self.view.show_error("Please type 'current' or 'historical' (or 'cancel').")
            return
            
    # Defining the 'chart' screen
    def _handle_chart(self):
        self.view.show_info("Chart generator (one or more tickers). Type 'cancel' to go back to the home screen.")

        raw = input("Tickers (comma-separated, e.g., AAPL, MSFT): ").strip()
        if raw.lower() == "cancel":
            self._go_home()
            return
        
        tickers = [t.strip().upper() for t in raw.split(",") if t.strip()]
        if not tickers:
            self.view.show_error("Please enter at least one ticker.")
            return
        
        period = input("Period (e.g., 1mo, 3mo, 6mo, 1y, 5y, max (deafult is '1y')): ").strip() or "1y"
        if period.lower() == "cancel":
            self._go_home()
            return
        
        interval = input("Interval between data points (e.g., 1d, 1wk, 1mo (default is '1d')): ").strip() or "1d"
        if interval.lower() == "cancel":
            self._go_home()
            return
        
        normalize = input("Normalize to 100 at start? (yes or no (default no)): ").strip().lower() or "no"
        if normalize == "cancel":
            self._go_home()
            return
        do_normalize = normalize.startswith("yes")

        try:
            import yfinance as yf
            import pandas as pd
        except Exception as e:
            self.view.show_error(f"Failed to import dependencies: {e}")
            return
        
        combined = None
        valid = []

        for t in tickers:
            try:
                df = yf.Ticker(t).history(period=period, interval=interval)
            except Exception as e:
                self.view.show_error(f"Failed to fetch data for {t}: {e}")
                continue

            if df is None or df.empty:
                self.view.show_error(f"No data for {t} (period={period}, interval={interval}). Skipping.")
                continue

            s = df["Close"].rename(t)
            if do_normalize and not s.empty:
                s = (s / s.iloc[0]) * 100

            combined = s.to_frame() if combined is None else combined.join(s, how="outer")
            valid.append(t)

        if not valid or combined is None or combined.empty:
            self.view.show_error("No valid data retrieved for the provided tickers.")
            return

        # Delegating the rendering process to the 'view' folder
        self.view.render_prices_chart(combined, valid, period, interval, do_normalize)
        self._go_home()