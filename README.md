## Portfolio Tracker (CLI)

This is an application to track an investment portfolio. It has multiple functionalities such as portfolio overviews, current and historical prices/charts, diversification insights and an option to run a 15-year Monte Carlo simulation (100k paths) to forecast future portfolio values. Everything is made possible by real data from Yahoo Finance.

## Requirements
- Python 3.10+
- Internet connection

## Install & run
Open the terminal and create a virtual environment with:

python -m venv .venv

Activate the virtual environment:

- macOS/Linux:
source .venv/bin/activate
- Windows PowerShell:
.venv\Scripts\Activate.ps1

Then install the dependencies:

pip install -r requirements.txt

Finally run the app from the project root:

python -m src.app

## Project Structure
The project structure follows the MVC Architecture, meaning that:

- The controller/main_controller.py routes commands and calls model + view files.
- The model/portfolio.py handles all calculations with regards to assets, portfolio, prices, weights, charts and simulations.
- The view/cli_view.py handles the rendering process of all tables and graphs.

These folders/files, including the app.py file, are located in the overall src/ folder. There is also another overall folder called out/, which stores all the genrated charts.

## How to use
First launch the app according to the above instructions. The user sees a prompt (>), which allows the user to type a command. Pressing 'Enter' activates the command. The user can always get an overview of all commands by typing 'help'. The application is closed when the user types 'quit' or 'exit'.

## Explanation of commands

add_assets:
This command allows the user to add a new asset to the portfolio or increase an existing position. The user is guided via follow-up questions to fill in all the specifications such as sector, quantity etc. The user can abort at any time by typing 'cancel'. The application also makes sure that the inputted ticker does not consist solely of numbers and that the quantity and purchase price are strictly positive. The 'increase_position' function also checks if the asset is indeed already existing.

portfolio:
This command allows the user to see a live overview of their portfolio including current market values for each asset and gains/losses for the overall portfolio.

simulate:
This command allows the user to forecast future portfolio values. The user can choose the history period used to estimate the returns and after that it can choose between conservative, neutral or optimistic scenarios too see the effects.

weights:
This command acts as a diversification insight. The user can show portfolio weights by asset / asset class / sector. This way users get an overview in what ways their portfolio is diversified.

price:
This command allows the user to see the current or historical price for a ticker. The user can choose the length of the historical lookack.

chart:
This command allows the user to save a price chart for one or more tickers. The user can choose the period (how long the data goes back) and the interval (how granular the data is). After this choice, the user can choose to normalize the data. This allows for better comparison between assets.

## Example session

1. 'add_assets'
- 'new_asset'
- AAPL
- Technology
- Equity
- 10
- 250

- 'add_assets'
- 'new_asset'
- HIMS
- Healthcare
- Equity
- 40
- 50

- 'add_assets'
- 'new_asset'
- VWRL.as
- ETF
- ETF
- 30
- 120

2. 'portfolio'

3. 'weights'
- sector

4. 'simulate'
- 5y
- neutral

5. 'price'
- AAPL
- historical
- 1mo

6. 'chart'
- AAPL, HIMS, VWRL.as
- 1y
- 1d
- yes

7. 'quit'


## Additional notes
- The user can type 'cancel' to abort at any time or 'quit'/'exit' to stop the application.

- Data source: Yahoo Finance may be delayed or incomplete.

- Weights: It uses current market value if available, otherwise it falls back to transaction cost.

- Simulation: It estimates daily log returns from the chosen history and then annualizes mu and sigma. The choice of scenario scales these factors (e.g. conservative lowers mu and raises sigma). Mixed trading calendars are aligned by forward-filling prices across non-trading days.

- Be careful when typing a ticker. Even though I have tried to make a safety net so that it doesn't matter if you use all capital symbols or not, it might cause problems if you make a typo.