from tabulate import tabulate

# Importing classes from different files/folders.
from src.view.cli_view import CLIView
from src.model.portfolio import Portfolio, Asset

# Initiating class of controller
class MainController:
    def __init__(self):
        self.view = CLIView()
        self._running = True
        self.portfolio = Portfolio()
    
    # Making sure that user sees a welcome message and the overview of available commands
    def run(self):
        self._go_home()

        # Setting up responses within the app including error messages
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
            else:
                self.view.show_error("Unknown command. Type 'help' to see the available commands.")

    # Defining home screen
    def _go_home(self):
        self.view.show_welcome()
        self.view.show_help()

    # Defining 'add_assets' screen with two options for the user
    def _handle_add(self):
        self.view.show_info("Would you like to add a new asset or increase an existing position?")
        self.view.show_info("Type 'new_asset' or 'increase_position'.\n")
        self.view.show_info("You can type 'cancel at any point to return to the home screen.")

        choice = input("> ").strip().lower()
        if choice == "cancel":
            self.view.show_info("Addition canceled.")
            self._go_home
            return
        
        if choice == "new_asset":
            self._handle_new_asset()
        elif choice == "increase_position":
            self._handle_increase_position()
        else:
            self.view.show_error("Unknown choice. Please type either 'new_asset' or 'increase_position'.")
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
        if not assets:
            self.view.show_info("Your portfolio is empty. Use 'add_assets' to add positions.")
            return
        
        table = []
        for a in assets:
            table.append([
                a.ticker,
                a.sector,
                a.asset_class,
                a.quantity,
                f"{a.purchase_price:.2f}",
                f"{a.total_cost:.2f}",
            ])
        
        headers = ["Ticker", "Sector", "Asset Class", "Quantity", "Purchase Price", "Total Cost"]
        print ("\nCurrent Portfolio:\n")
        print(tabulate(table, headers=headers, tablefmt="fancy_grid"))
        print()