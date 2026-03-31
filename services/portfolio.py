import json
import os

DATA_PATH = os.getenv("DATA_PATH", "./data/")
PORTFOLIO_FILE = os.path.join(DATA_PATH, "portfolio.json")


def load_portfolio_entries():
    try:
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def save_portfolio_entries(entries):
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def group_positions(entries):
    positions = {}

    for item in entries:
        symbol = item["symbol"]
        quantity = item["quantity"]
        price = item["price"]

        if symbol not in positions:
            positions[symbol] = {
                "quantity": 0,
                "total_cost": 0.0,
            }

        positions[symbol]["quantity"] += quantity
        positions[symbol]["total_cost"] += quantity * price

    return positions


def add_position(symbol: str, quantity: float, price: float):
    entries = load_portfolio_entries()

    entries.append({
        "symbol": symbol.upper(),
        "quantity": quantity,
        "price": price,
    })

    save_portfolio_entries(entries)


def remove_position(symbol: str):
    entries = load_portfolio_entries()
    symbol = symbol.upper()

    new_entries = [e for e in entries if e["symbol"] != symbol]

    if len(new_entries) == len(entries):
        return False

    save_portfolio_entries(new_entries)
    return True
