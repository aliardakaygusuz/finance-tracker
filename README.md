# Finance Tracker

A terminal program for managing a personal portfolio, tracking coin prices live, and calculating profit/loss.

## Description

This program is a tool for viewing and managing a personal portfolio, tracking any coin live, and calculating profit/loss. If we think of it as a brokerage, it lets you deposit money into your account, withdraw money, and buy and sell coins (stocks, ETFs, etc. may be added later), and it calculates the profit/loss on them. It also shows which coins you currently hold. The portfolio list is stored in JSON format. Live coin prices are fetched from the CoinGecko API, so the available data is limited and not every coin may be available. All operations are calculated in USD.

## Files

- **project.py**: The main part of the program. The whole working system is kept here.
- **test_project.py**: Tests the correctness of the profit/loss function and of buying and selling.
- **requirements.txt**: `requests` is used to fetch live prices from the web, and `pytest` is needed to run `test_project.py`.
- **data.json**: Created automatically when `project.py` runs for the first time. The current balance and portfolio are kept inside it. It is not included in this repository because it holds personal data.

## Functions

- `main`: Used as the main menu (see "How `main` works" below).
- `show_balance`: Prints the current balance with two digits after the decimal point.
- `deposit_money` / `withdraw_money`: Add money to or take money out of the balance. Invalid or negative amounts are rejected.
- `portfolio_operations`: The portfolio menu for showing the portfolio, buying and selling.
- `load_data` / `save_data`: Used for saving data to JSON. `load_data` opens the JSON file and creates it if it does not exist or is broken, and `save_data` saves the data.
- `get_price`: Fetches the live price of a coin from CoinGecko. If the coin does not exist or is misspelled, it raises an error.
- `live_data`: Asks for a coin name and shows its live price.
- `buy_asset` / `sell_asset`: Buying and selling coins happens here. If the coin was bought before, the existing portfolio entry is updated.
- `show_portfolio`: Lists the coins in the portfolio with their quantity, average cost, current price and profit/loss.
- `calculate_pnl`: Calculates profit or loss.

### How `main` works

First, the `main` function loads the JSON file. If the file exists, it is read; if not, it is created with starting values (balance and portfolio). Then an infinite loop starts, because this program is not meant to run only once. It must keep running until the user decides to finish. Next, an `if/elif/else` block takes the user's choice and calls the matching function. After each call that changes data, the data is saved so it always stays up to date. If the user wants to quit, they can enter 6 and the program ends with `break`. If the user enters an invalid choice, they see an error message, but the program keeps running.

## Design Decisions

**Why do `buy_asset`, `sell_asset` and `calculate_pnl` have no `input` or `print`?** These functions only perform calculations. They do not deal with the keyboard or the screen. This way the code is easy to test, can be reused with different interfaces, and errors are passed outside with `ValueError`.

**Why JSON?** JSON is persistent, takes up little space, works fast, and is easy to read. Saving the data after each operation also prevents data loss if the program is closed unexpectedly.

**Why CoinGecko?** It is free and its data can be fetched quickly.

**How is the average cost calculated?** When the same coin is bought at different prices, the total amount paid is divided by the total quantity. For example, if 2 units are bought at 30 and 2 units at 50, the average cost is ((2 × 30) + (2 × 50)) / 4 = 40. When a sale is made, the average cost of the remaining coins does not change. Only the remaining quantity decreases. This average cost is stored so that profit or loss can be calculated against the current price.

**How is profit/loss calculated?** The difference between the current price and the average buy price is multiplied by the quantity, which gives the amount (the net gain or loss in USD). The same difference divided by the buy price gives the percentage. A positive result means profit and a negative result means loss.

```
amount = (current_price - buy_price) * quantity
percentage = (current_price - buy_price) / buy_price * 100
```

**Why does the code use `ValueError`?** The calculation and portfolio functions raise a `ValueError` instead of printing a message when something goes wrong. This way the interface decides how to handle the error. The menu catches it with `except ValueError as e` and shows the message to the user with `print(e)`. This separation makes the code cleaner and easier to maintain.

**Why `portfolio.copy()`?** `buy_asset` and `sell_asset` do not modify the original portfolio directly. They create a copy with `portfolio.copy()` and make the changes on this copy. This prevents the data from being corrupted if an error occurs during the transaction (for example, insufficient balance). When the transaction is successful, the function returns the updated balance and the new portfolio together.

## How to Run

```
pip install -r requirements.txt
python project.py
```

To run the tests:

```
pytest
```

## Future Improvements

- Add currency exchange (dollar, euro, etc.) using live data.
- Add stocks, ETFs and similar assets.
- Add a transaction history and show profit/loss over time on a chart.
- Add user accounts with passwords to increase data security.
- Send an alert when a tracked coin rises or falls by a certain amount.
