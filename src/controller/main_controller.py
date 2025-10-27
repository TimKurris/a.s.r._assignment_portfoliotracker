# Importing from other folders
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
            elif cmd == "weights":
                self._handle_weights()
            elif cmd == "simulate":
                self._handle_simulation()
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
        
        asset_class = self.view.ask_non_numeric_text("Asset class (e.g., Equity, Bond, Cash, ETF)", normalize=str.upper)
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
        if not assets:
            self.view.show_info("Your portfolio is empty. Use 'add_assets' to add positions.")
            return
        
        name_dict = self.portfolio.refresh_market()
        
        rows = []
        for a in assets:
            tot_cost = a.total_cost
            cur_price = a.current_price
            cur_value = a.current_value
            u_gain = a.unrealized_gain
            ret_pct = a.return_pct
            
            rows.append([
                a.ticker,
                name_dict.get(a.ticker, a.ticker),
                a.sector,
                a.asset_class,
                a.quantity,
                f"{a.purchase_price:.2f}",
                f"{tot_cost:.2f}",
                ("N/A" if cur_price is None else f"{cur_price:.2f}"),
                ("N/A" if cur_value is None else f"{cur_value:.2f}"),
                ("N/A" if u_gain is None else f"{u_gain:.2f}"),
                ("N/A" if ret_pct is None else f"{ret_pct:.2f}%"),
            ])

        
        summary = {
            "total_invested": self.portfolio.total_invested_value(),
            "total_current": self.portfolio.total_current_value(),
            "total_gain": self.portfolio.total_unrealized_gain(),
            "total_return_pct": self.portfolio.total_return_pct(),
        }

        self.view.render_portfolio_with_market(rows, summary)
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
        
        # Creating the 'current' price screen
        if mode in ("", "current"):
            try:
                df_cur = self.portfolio.get_current_price_df(ticker)
            except Exception as e:
                self.view.show_error(f"Failed to fetch price for {ticker}: {e}")
                return
            
            self.view.render_price_table(df_cur, ticker)
            self._go_home()
            return
    
        # Creating the 'historical' price screen
        elif mode == "historical":
            period = input("Period (e.g., 1mo, 3mo, 6mo, 1y, 5y, max (default is '1mo')): ").strip() or "1mo"
            if period.lower() == "cancel":
                self._go_home()
                return
            
            try:
                df_hist = self.portfolio.get_history_df(ticker, period=period, interval="1d")
            except Exception as e:
                self.view.show_error(f"Failed to fetch price history for {ticker}: {e}")
                return
            
            self.view.render_price_table(df_hist, ticker, period=period)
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
            combined, valid = self.portfolio.get_timeseries(tickers=tickers, period=period, interval=interval, normalize=do_normalize,)
        except Exception as e:
            self.view.show_error(f"Failed to prepare chart data: {e}")
            return
        
        if not valid or combined is None or combined.empty:
            self.view.show_error("No valid data retrieved for the provided ticker(s).")
            return
        
        self.view.render_prices_chart(combined, valid, period, interval, do_normalize)
        self._go_home

        # Delegating the rendering process to the 'view' folder
        self.view.render_prices_chart(combined, valid, period, interval, do_normalize)
        self._go_home()

    # Method that handles the 'weights' command
    def _handle_weights(self):
        if self.portfolio.is_empty():
            self.view.show_info("Your portfolio is empty. Add assets first.")
            return
        
        _ = self.portfolio.refresh_market()

        self.view.show_info(f"\nCurrent portfolio value: {self.portfolio.total_current_value():,.2f}\n")

        self.view.show_info("Show weights by: asset / asset_class / sector")
        choice = input("> ").strip().lower() or "asset"
        if choice not in ["asset", "asset_class", "sector"]:
            self.view.show_error("Invalid choice. Please choose: asset / asset class / sector.")
            return
        
        try:
            rows, total = self.portfolio.group_weights(group_by=choice, use_current=True)
        except Exception as e:
            self.view.show_error(f"Failed to compute weights: {e}")
            return
        
        if not rows or total <= 0:
            self.view.show_error("Cannot calculate weights: no values available.")
            return
        
        table_rows = [[k, f"{v:,.2f}", f"{w:.2f}%"] for (k, v, w) in rows]

        self.view.render_weights_table(table_rows, title=f"Weights by {choice}:")
        self._go_home()


    # Method that handels the simulation input
    def _handle_simulation(self):
        if self.portfolio.is_empty():
            self.view.show_info("Your portfolio is empty. Add assets first.")
            return
        
        self.portfolio.refresh_market()

        self.view.show_info("Choose history period for estimating returns (default 5y): 1y / 3y / 5y / 10y / max")
        history_period = (input("> ").strip().lower() or "5y")
        allowed_periods = {"1y", "3y", "5y", "10y", "max"}
        if history_period not in allowed_periods:
            self.view.show_info("Unknown period, thus using default '5y'.")
            history_period = "5y"
        
        self.view.show_info("Choose scenario (default neutral): conservative / neutral / optimistic")
        scenario = (input("> ").strip().lower() or "neutral")

        SCENARIOS = {
            "conservative": (0.6, 1.2),
            "neutral": (1.0, 1.0),
            "optimistic": (1.2, 0.9),
        }
        mu_scale, sigma_scale = SCENARIOS.get(scenario, (1.0, 1.0))

        try:
            results = self.portfolio.simulate_future(years=15, paths=100_000, history_period=history_period, mu_scale=mu_scale, sigma_scale=sigma_scale,)
        except Exception as e:
            self.view.show_error(f"Simulation failed: {e}")
            return
        
        self.view.render_simulation_assumptions(results["assumptions"])

        terminal_stats = {
            "percentiles": results["percentiles"],
            "expected": results["expected"],
            "prob_loss": results["prob_loss"],
            "horizon_years": 15,
            "n_paths": 100_000,
            "v0": results["v0"],
        }
        self.view.render_simulation_summary(terminal_stats)
        self._go_home()

        from datetime import datetime
        import os
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        out_path = os.path.join("out", "charts", f"simulation_fanchart_{ts}.png")
        self.view.render_simulation_fanchart(results["years"], results["bands"], out_path)