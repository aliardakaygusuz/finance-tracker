import json
import requests


def main():
    data = load_data()
    balance = data.get("balance", 0.0)
    portfolio = data.get("portfolio", {})

    save_data(data)
    while True:
        print("")
        print("***MENU***")
        print("1-Show Balance")
        print("2-Deposit Money")
        print("3-Withdraw Money")
        print("4-Portfolio Operations")
        print("5-Live Data")
        print("6-Exit")

        choice = input("Your choice: ")
        print("\n")
        if choice == "1":
            show_balance(balance)

        elif choice == "2":
            balance = deposit_money(balance)
            data["balance"] = balance
            save_data(data)

        elif choice == "3":
            balance = withdraw_money(balance)
            data["balance"] = balance
            save_data(data)

        elif choice == "4":
            balance, portfolio = portfolio_operations(balance, portfolio)
            data["balance"] = balance
            data["portfolio"] = portfolio
            save_data(data)

        elif choice == "5":
            live_data()

        elif choice == "6":
            print("Shutting down...")
            break
        else:
            print("Invalid input")


def show_balance(balance):
    print(f"Your current balance is {balance:.2f} USD")


def deposit_money(balance):
    try:
        amount = float(input("How much money do you want to deposit? "))
        if amount <= 0:
            print("Cannot be 0 or less than 0")
            return balance
        else:
            balance += amount
            return balance
    except ValueError:
        print("Invalid number")
        return balance


def withdraw_money(balance):
    try:
        amount = float(input("How much money do you want to withdraw? "))
        if amount <= 0:
            print("Cannot be less than 0")
            return balance
        if amount > balance:
            print("You do not have sufficient balance")
            return balance
        else:
            balance -= amount
            return balance
    except ValueError:
        print("Invalid number")
        return balance


def portfolio_operations(balance, portfolio):
    while True:
        print("Options:")
        print("1-Show portfolio")
        print("2-Add to portfolio")
        print("3-Remove from portfolio")
        print("4-Return to main menu")

        choice = input("Your choice: ")
        if choice == "1":
            show_portfolio(portfolio)
        elif choice == "2":
            try:
                coin_id = input("Coin name: ").lower()
                quantity = float(input("Quantity: "))
                price = get_price(coin_id, "usd")
                balance, portfolio = buy_asset(balance, portfolio, coin_id, quantity, price)
                print(f"Current balance: {balance}")
            except ValueError as e:
                print(e)

        elif choice == "3":
            try:
                coin_id = input("Coin name: ").lower()
                quantity = float(input("Quantity: "))
                price = get_price(coin_id, "usd")
                balance, portfolio = sell_asset(balance, portfolio, coin_id, quantity, price)
                print(f"Current balance: {balance}")
                if coin_id not in portfolio:
                    print("Sold completely")
            except ValueError as e:
                print(e)
        elif choice == "4":
            print("Returning to main menu...")
            break
        else:
            print("Invalid choice")
    return balance, portfolio


def get_price(coin_id, currency="usd"):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies={currency}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        raise ValueError("Could not fetch price")

    if coin_id not in data:
        raise ValueError("Coin not found")

    return data[coin_id][currency]


def live_data():
    coin_name = input("Enter coin name: ").lower()

    try:
        price = get_price(coin_name)
        print(f"{price}")
    except ValueError as e:
        print(e)


def buy_asset(balance, portfolio, coin_id, quantity, price):
    coin_id = coin_id.lower()
    if quantity <= 0:
        raise ValueError("Cannot be 0 or less than 0.")

    cost = quantity * price
    if cost > balance:
        raise ValueError("Insufficient balance.")

    new_portfolio = portfolio.copy()

    if coin_id in new_portfolio:
        old_quantity = new_portfolio[coin_id]["quantity"]
        old_cost = new_portfolio[coin_id]["avg_cost"]
        new_quantity = old_quantity + quantity
        new_cost = ((old_quantity * old_cost) + (quantity * price)) / new_quantity
        new_portfolio[coin_id] = {"quantity": new_quantity, "avg_cost": new_cost}
    else:
        new_portfolio[coin_id] = {"quantity": quantity, "avg_cost": price}

    new_balance = balance - cost
    return new_balance, new_portfolio


def sell_asset(balance, portfolio, coin_id, quantity, price):
    coin_id = coin_id.lower()

    if coin_id not in portfolio:
        raise ValueError("Not in portfolio")

    if quantity <= 0:
        raise ValueError("Cannot be 0 or less than 0")
    if quantity > portfolio[coin_id]["quantity"]:
        raise ValueError("You do not have this much")

    new_portfolio = portfolio.copy()

    remaining = portfolio[coin_id]["quantity"] - quantity

    if remaining == 0:
        del new_portfolio[coin_id]

    else:
        new_portfolio[coin_id] = {"quantity": remaining, "avg_cost": portfolio[coin_id]["avg_cost"]}

    revenue = quantity * price
    new_balance = balance + revenue
    return new_balance, new_portfolio


def show_portfolio(portfolio):
    if not portfolio:
        print("Portfolio is empty")
        return
    print("--- Portfolio ---")
    for coin_id, info in portfolio.items():
        quantity = info["quantity"]
        buy_price = info["avg_cost"]
        print(
            f"{coin_id}: Quantity = {quantity}, "
            f"Avg. Cost = {buy_price:.4f}"
        )
        try:
            current_price = get_price(coin_id, "usd")
            amount, percentage = calculate_pnl(quantity, buy_price, current_price)
            print(f"Current Price: {current_price:.4f} USD ||| Profit/Loss: {amount:+.2f} USD ({percentage:+.2f}%)")
        except ValueError as e:
            print(f"Could not fetch current price ({coin_id}): {e}")


def calculate_pnl(quantity, buy_price, current_price):
    if buy_price <= 0:
        raise ValueError("Buy price cannot be less than 0")

    amount = (current_price - buy_price) * quantity
    percentage = (current_price - buy_price) / buy_price * 100

    return amount, percentage


def load_data(filename="data.json"):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        record = {
            "balance": 0.0,
            "portfolio": {}
        }
        save_data(record, filename)
        return record


def save_data(data, filename="data.json"):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file)


if __name__ == "__main__":
    main()