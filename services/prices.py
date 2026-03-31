import time
from connectors.prices import get_quote_data


def evaluate_portfolio(positions: dict):
    evaluated_positions = {}
    total_buy_value = 0.0
    total_current_value = 0.0

    for symbol, position in positions.items():
        quantity = position["quantity"]
        total_cost = position["total_cost"]
        average_buy_price = total_cost / quantity if quantity else 0.0

        total_buy_value += total_cost

        quote_data = get_quote_data(symbol)
        time.sleep(0.5)

        if quote_data is None:
            evaluated_positions[symbol] = {
                "quantity": quantity,
                "average_buy_price": average_buy_price,
                "live_price": None,
                "current_value": None,
                "profit": None,
                "performance_pct": None,
                "day_change_pct": None,
            }
            continue

        live_price = quote_data["price"]
        day_change_pct = quote_data["change_pct"]
        current_value = quantity * live_price
        profit = current_value - total_cost
        performance_pct = (profit / total_cost) * 100 if total_cost else 0.0

        total_current_value += current_value

        evaluated_positions[symbol] = {
            "quantity": quantity,
            "average_buy_price": average_buy_price,
            "live_price": live_price,
            "current_value": current_value,
            "profit": profit,
            "performance_pct": performance_pct,
            "day_change_pct": day_change_pct,
        }

    return {
        "positions": evaluated_positions,
        "total_buy_value": total_buy_value,
        "total_current_value": total_current_value,
        "total_profit": total_current_value - total_buy_value,
    }
