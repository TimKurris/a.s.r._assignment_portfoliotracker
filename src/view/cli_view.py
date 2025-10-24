# Initiating class for user view
class CLIView:

    # Defining the welcome message
    def show_welcome(self):
        print("Welcome to the Portfolio Tracker!\n")

    # Defining the available commands, which can be recalled by the 'help' command
    def show_help(self):
        print(
            "Available commands:\n"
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