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
            else:
                self.view.show_error("Unknown command. Type 'help' to see the available commands.")

    # Defining home screen
    def _go_home(self):
        self.view.show_welcome()
        self.view.show_help()

    # Setting up the follow-up questions after selecting the 'add_assets' command. It also makes sure the user can cancel at any time.
    def _handle_add(self):
        self.view.show_info("Adding a new asset. You can type 'cancel' at any point to go back to the home screen.")

        ticker = self.view.ask_non_numeric_text("Ticker (e.g., AAPL, MSFT)", normalize=str.upper)
        if ticker == "__CANCEL__":
            self.view.show_info("Addition canceled.\n")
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