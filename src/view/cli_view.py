import re

# Initiating class for user view
class CLIView:

    # Defining the welcome message
    def show_welcome(self):
        print("\nWelcome to the Portfolio Tracker!\n")

    # Defining the available commands, which can be recalled by the 'help' command
    def show_help(self):
        print(
            "Available commands:\n"
            "add_assets: Add an asset to your portfolio.\n"
            "portfolio: Overview of current portfolio.\n"
            "help: Overview of available commands.\n"
            "quit/exit: Closing the app.\n"
        )
    
    # Modifying the input sign
    def prompt(self) -> str:
        return input("> ").strip()
    
    # Defining the error message
    def show_error(self, message: str):
        print(f"{message}")

    # Defining the closing statement
    def show_info(self, message: str):
        print(message)

    # Making sure that the input is not solely numeric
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
    
    # Making sure the input is a positive number
    def ask_positive_float(self, label: str) -> float | str:
        while True:
            raw = input(f"{label}: ").strip()
            if raw.lower() == "cancel":
                return "__CANCEL__"
            try:
                value2 = float(raw)
                if value2 <= 0:
                    raise ValueError
                return value2
            except ValueError:
                self.show_error("Please enter a positive number or type 'cancel'.")

    # Defining the confirmation output
    def show_added_asset(self, asset):
        print(
            f"\nAdded: {asset.ticker} | Sector: {asset.sector} | Class: {asset.asset_class} | Quantity: {asset.quantity} | Purchase Price: {asset.purchase_price} \n"
        )