import sys
from services.social import evaluate_social
from utils.filters import parse_filter_args
from services.alerts import get_alerts
from services.explain import explain_symbol
from rich.console import Console
from rich.table import Table
from services.scanner import scan_market, get_top_scanner_headlines, summarize_scan_results
from services.portfolio import (
    load_portfolio_entries,
    group_positions,
    add_position,
    remove_position,
)
from services.prices import evaluate_portfolio
from services.news import get_news_headlines
from connectors.prices import get_quote_data

console = Console()

def format_quantity(q):
    return str(int(q)) if q == int(q) else f"{q:.2f}"

def run():
    if len(sys.argv) < 2:
        print("Usage: python app.py [command]")
        return

    command = sys.argv[1]

    if command == "hello":
        print("Portfolio CLI is running 🚀")

    elif command == "portfolio":
        entries = load_portfolio_entries()

        if not entries:
            print("No portfolio found.")
            return

        positions = group_positions(entries)

        print("Your Portfolio:\n")
        for symbol, position in positions.items():
            quantity = position["quantity"]
            total_cost = position["total_cost"]
            average_buy = total_cost / quantity if quantity else 0

            print(
                f"{symbol}: {quantity} shares | "
                f"avg buy ${average_buy:.2f} | "
                f"total cost ${total_cost:.2f}"
            )

    elif command == "price":
        if len(sys.argv) < 3:
            print("Usage: python app.py price [SYMBOL]")
            return

        symbol = sys.argv[2].upper()
        quote = get_quote_data(symbol)

        if quote is None:
            print(f"No price found for {symbol}.")
            return

        print(
            f"{symbol}: ${quote['price']:.2f} "
            f"({quote['change_pct']:+.2f}%)"
        )

    elif command == "social":
        if len(sys.argv) < 3:
            console.print("[red]Usage: python app.py social SYMBOL[/red]")
            return

        symbol = sys.argv[2].upper()
        data = evaluate_social(symbol)

        console.print(f"\n[bold cyan]{symbol}[/bold cyan]")
        console.print(f"Source: {data['source']}")
        console.print(f"Mentions: {data['mentions']}")
        console.print(f"Level: {data['level']}")

        if not data["posts"]:
            console.print("[dim]No social posts found.[/dim]")
            return

        console.print("\n[bold]Top Posts:[/bold]")
        for post in data["posts"][:5]:
            console.print(f"• {post['title']}")
            console.print(f"  [dim]r/{post['subreddit']}[/dim]")

    elif command == "explain":
        if len(sys.argv) < 3:
            console.print("[red]Usage: python app.py explain SYMBOL[/red]")
            return

        symbol = sys.argv[2].upper()
        data = explain_symbol(symbol)

        if data is None:
            console.print(f"[red]No data found for {symbol}.[/red]")
            return

        console.print(f"\n[bold cyan]{symbol}[/bold cyan]")
        console.print(f"Price: ${data['price']:.2f}")
        
        change_text = f"{data['change_pct']:+.2f}%"
        if data["change_pct"] >= 0:
            change_text = f"[green]{change_text}[/green]"
        else:
            change_text = f"[red]{change_text}[/red]"

        console.print(f"Day move: {change_text}")
        console.print(f"\n[bold]Insight:[/bold]")
        console.print(f"{data['explanation']}")

        console.print(
            f"\nSignal: [bold]{data['signal']}[/bold] "
            f"[dim]({data['confidence']} confidence)[/dim]"
        )

        if data["reasons"]:
            reasons_text = ", ".join(data["reasons"])
            console.print(f"Drivers: {reasons_text}")

        console.print(f"[dim]News count: {data['news_count']}[/dim]")
        console.print(f"[dim]Social mentions: {data['social_mentions']}[/dim]")

        console.print("\n[bold]Top Headlines:[/bold]")

        if not data["headlines"]:
            console.print("[dim]No headlines found.[/dim]")
        else:
            for item in data["headlines"]:
                console.print(f"• {item['headline']}")
                console.print(f"  [dim]Source: {item['source']}[/dim]")

        # 👇 HIER KOMMT SOCIAL (gleich eingerückt wie oben!)
        if data["social_mentions"] > 0:
            console.print("\n[bold]Social Activity:[/bold]")
            console.print(f"[dim]Mentions: {data['social_mentions']}[/dim]")

            if data.get("social_posts"):
                for post in data["social_posts"][:3]:
                    console.print(f"• {post['title']}")
                    console.print(f"  [dim]r/{post['subreddit']}[/dim]")
    elif command == "show":
        entries = load_portfolio_entries()

        if not entries:
            console.print("[red]No portfolio found.[/red]")
            return

        positions = group_positions(entries)
        portfolio_data = evaluate_portfolio(positions)

        table = Table(title="Portfolio Overview")
        table.add_column("Symbol", style="bold")
        table.add_column("Shares")
        table.add_column("Avg Buy")
        table.add_column("Live")
        table.add_column("Value")
        table.add_column("Profit/Loss")
        table.add_column("Performance")
        table.add_column("Day Move")

        for symbol, data in portfolio_data["positions"].items():
            quantity = data["quantity"]
            average_buy_price = data["average_buy_price"]
            live_price = data["live_price"]
            current_value = data["current_value"]
            profit = data["profit"]
            performance_pct = data["performance_pct"]
            day_change_pct = data["day_change_pct"]

            if live_price is None:
                table.add_row(
                    symbol,
                    format_quantity(quantity),
                    f"${average_buy_price:.2f}",
                    "n/a",
                    "n/a",
                    "n/a",
                    "n/a",
                    "n/a",
                )
                continue

            profit_text = f"${profit:.2f}"
            performance_text = f"{performance_pct:+.2f}%"
            day_text = f"{day_change_pct:+.2f}%"

            if profit >= 0:
                profit_text = f"[green]{profit_text}[/green]"
                performance_text = f"[green]{performance_text}[/green]"
            else:
                profit_text = f"[red]{profit_text}[/red]"
                performance_text = f"[red]{performance_text}[/red]"

            if day_change_pct >= 0:
                day_text = f"[green]{day_text}[/green]"
            else:
                day_text = f"[red]{day_text}[/red]"

            table.add_row(
                symbol,
                format_quantity(quantity),
                f"${average_buy_price:.2f}",
                f"${live_price:.2f}",
                f"${current_value:.2f}",
                profit_text,
                performance_text,
                day_text,
            )

        console.print(table)

        total_profit = portfolio_data["total_profit"]
        total_profit_text = f"${total_profit:.2f}"

        if total_profit >= 0:
            total_profit_text = f"[green]{total_profit_text}[/green]"
        else:
            total_profit_text = f"[red]{total_profit_text}[/red]"

        console.print("\n[bold]Totals:[/bold]")
        console.print(f"Buy value: ${portfolio_data['total_buy_value']:.2f}")
        console.print(f"Current value: ${portfolio_data['total_current_value']:.2f}")
        console.print(f"Total profit: {total_profit_text}")

    elif command == "add":
        if len(sys.argv) < 5:
            print("Usage: python app.py add SYMBOL QUANTITY PRICE")
            return

        symbol = sys.argv[2]
        quantity = float(sys.argv[3])
        price = float(sys.argv[4])

        add_position(symbol, quantity, price)
        print(f"{symbol.upper()} added.")

    elif command == "remove":
        if len(sys.argv) < 3:
            print("Usage: python app.py remove SYMBOL")
            return

        symbol = sys.argv[2]

        success = remove_position(symbol)

        if success:
            print(f"{symbol.upper()} removed.")
        else:
            print(f"{symbol.upper()} not found.")

    elif command == "scan":

        args = sys.argv[2:]
        filters = parse_filter_args(args)

        filter_label = filters["filter_label"]
        min_score = filters["min_score"]
        top_n = filters["top_n"]

        results = scan_market()

        if not results:
            console.print("[red]No scan results available.[/red]")
            return

        summary = summarize_scan_results(results)

        console.print("[bold]Market Summary:[/bold]")
        console.print(
            f"[bold magenta]{summary['momentum + news']}[/bold magenta] momentum + news | "
            f"[yellow]{summary['price mover']}[/yellow] price movers | "
            f"[cyan]{summary['news attention']}[/cyan] news attention | "
            f"[dim]{summary['normal']}[/dim] normal"
        )
        console.print()

        console.print("[bold]Active Scan Filters:[/bold]")

        if filter_label:
            console.print(f"[dim]label:[/dim] {filter_label}")

        if min_score is not None:
            console.print(f"[dim]min score:[/dim] {min_score}")

        console.print(f"[dim]top:[/dim] {top_n}")
        console.print()

        table = Table(title="Market Scanner")
        table.add_column("Symbol", style="bold")
        table.add_column("Live")
        table.add_column("Day Move")
        table.add_column("News")
        table.add_column("Score")
        table.add_column("Label")

        filtered_results = results

        # label filter
        if filter_label:
            filtered_results = [
                item for item in filtered_results
                if filter_label in item["label"]
            ]

        # score filter
        if min_score is not None:
            filtered_results = [
                item for item in filtered_results
                if item["score"] >= min_score
            ]

        # optional: normale rausnehmen, wenn kein Filter gesetzt
        if not filter_label:
            filtered_results = [
                item for item in filtered_results
                if item["label"] != "normal"
            ]

        if not filtered_results:
            console.print("[dim]No standout opportunities right now.[/dim]")
            return

        for item in filtered_results[:top_n]:
            change_text = f"{item['change_pct']:+.2f}%"

            if item["change_pct"] >= 0:
                change_text = f"[green]{change_text}[/green]"
            else:
                change_text = f"[red]{change_text}[/red]"

            label_text = item["label"]

            if item["label"] == "momentum + news":
                label_text = f"[bold magenta]{label_text}[/bold magenta]"
            elif item["label"] == "price mover":
                label_text = f"[yellow]{label_text}[/yellow]"
            elif item["label"] == "news attention":
                label_text = f"[cyan]{label_text}[/cyan]"
            else:
                label_text = f"[dim]{label_text}[/dim]"

            table.add_row(
                item["symbol"],
                f"${item['live_price']:.2f}",
                change_text,
                str(item["news_count"]),
                f"{item['score']:.1f}",
                label_text,
            )

        console.print(table)

        console.print("\n[bold]Top 3 Insights:[/bold]")

        top_symbols = [item["symbol"] for item in filtered_results[:3]]

        for item in filtered_results[:3]:
            symbol = item["symbol"]
            data = explain_symbol(symbol)

            console.print(f"\n[bold cyan]{symbol}[/bold cyan]")
            console.print("-" * len(symbol))

            if data is None:
                console.print(f"Price: ${item['live_price']:.2f}")

                change_text = f"{item['change_pct']:+.2f}%"
                if item["change_pct"] >= 0:
                    change_text = f"[green]{change_text}[/green]"
                else:
                    change_text = f"[red]{change_text}[/red]"

                console.print(f"Day move: {change_text}")
                console.print(
                    f"Signal: [bold]{item['label']}[/bold] [dim](scanner fallback)[/dim]"
                )
                console.print("[dim]Detailed explanation unavailable right now.[/dim]")
                continue

            change_text = f"{data['change_pct']:+.2f}%"
            if data["change_pct"] >= 0:
                change_text = f"[green]{change_text}[/green]"
            else:
                change_text = f"[red]{change_text}[/red]"

            console.print(f"Price: ${data['price']:.2f}")
            console.print(f"Day move: {change_text}")
            console.print(f"Signal: [bold]{data['signal']}[/bold] [dim]({data['confidence']} confidence)[/dim]")
            console.print(f"Insight: {data['explanation']}")

            if data["headlines"]:
                console.print("[bold]Top Headline:[/bold]")
                console.print(f"• {data['headlines'][0]['headline']}")
                console.print(f"  [dim]Source: {data['headlines'][0]['source']}[/dim]")
            else:
                console.print("[dim]No headlines found.[/dim]")

    elif command == "alerts":

        args = sys.argv[2:]
        filters = parse_filter_args(args)

        min_score = filters["min_score"] if filters["min_score"] is not None else 25.0
        top_n = filters["top_n"] if "--top" in args else None

        alerts = get_alerts(min_score=min_score, top_n=top_n)

        if not alerts:
            console.print("[dim]No alerts right now.[/dim]")
            return

        console.print("[bold]Active Alert Filters:[/bold]")
        console.print(f"[dim]min score:[/dim] {min_score}")

        if top_n is not None:
            console.print(f"[dim]top:[/dim] {top_n}")

        console.print()

        table = Table(title="Active Alerts")
        table.add_column("Symbol", style="bold")
        table.add_column("Price")
        table.add_column("Day Move")
        table.add_column("News")
        table.add_column("Score")
        table.add_column("Type")
        table.add_column("Social")

        for item in alerts:
            change_text = f"{item['change_pct']:+.2f}%"
            if item["change_pct"] >= 0:
                change_text = f"[green]{change_text}[/green]"
            else:
                change_text = f"[red]{change_text}[/red]"

            table.add_row(
                item["symbol"],
                f"${item['price']:.2f}",
                change_text,
                str(item["news_count"]),
                f"{item['score']:.1f}",
                f"[bold magenta]{item['label']}[/bold magenta]",
                str(item["social_mentions"]),
            )

        console.print(table)

    elif command == "news":
        entries = load_portfolio_entries()

        if not entries:
            print("No portfolio found.")
            return

        positions = group_positions(entries)

        for symbol in positions.keys():
            print(f"\nNews for {symbol}:")
            print("-" * (10 + len(symbol)))

            headlines = get_news_headlines(symbol, limit=5)

            if not headlines:
                print("No news found.")
                continue

            for item in headlines:
                print(f"- {item['headline']} ({item['source']})")

    else:
        print(f"Unknown command: {command}")
