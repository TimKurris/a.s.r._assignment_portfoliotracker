# Importing classes from different files/folders.
from src.view.cli_view import CLIView

# Initiating class of controller
class MainController:
    def __init__(self):
        self.view = CLIView()
        self._running = True
    
    # Making sure that user sees a welcome message and the overview of available commands
    def run(self):
        self.view.show_welcome()
        self.view.show_help()

        # Setting up responses within the app including error messages
        while self._running:
            try:
                line = self.view.prompt()
            except (EOFError, KeyboardInterrupt):
                self.view.show_info("\nGoodbye!")
                break

            if not line:
                continue

            if line.lower() in ("quit", "exit"):
                self.view.show_info("Goodbye!")
                self._running = False
            elif line.lower() == "help":
                self.view.show_help()
            else:
                self.view.show_error("Unknown command. Type 'help' to see the available commands.")