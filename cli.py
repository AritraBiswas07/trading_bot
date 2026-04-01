import os
import typer
from rich import print as rprint
from rich.panel import Panel
from rich.table import Table
from rich.console import Console
from rich.prompt import Prompt, Confirm, FloatPrompt
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.exceptions import BinanceBotError

# Initialize Typer CLI App
app = typer.Typer(
    name="Binance Futures Testnet Bot",
    help="CLI tool to place orders on the Binance Futures Testnet."
)
console = Console()

def extract_and_validate_keys():
    """Load keys from .env and ensure they exist."""
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        rprint("[bold red]Error:[/bold red] BINANCE_API_KEY and BINANCE_API_SECRET must be set in your .env file.")
        raise typer.Exit(code=1)
    
    return api_key, api_secret


@app.command()
def trade(
    symbol: str = typer.Argument(..., help="Trading Pair (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="BUY or SELL"),
    order_type: str = typer.Argument(..., help="MARKET, LIMIT, or STOP_MARKET"),
    quantity: float = typer.Argument(..., help="Amount of the asset to trade"),
    price: float = typer.Option(None, help="Price per unit (required for LIMIT orders)"),
    stop_price: float = typer.Option(None, help="Trigger price (required for STOP_MARKET orders)")
):
    """
    Place a new order on the Binance Futures Testnet.
    """
    # 1. Credentials
    api_key, api_secret = extract_and_validate_keys()

    # 2. UI Summary Output Before Action
    summary_table = Table(title="Order Request Summary", show_header=False)
    summary_table.add_column("Property", style="cyan")
    summary_table.add_column("Value", style="bold")
    summary_table.add_row("Symbol", symbol.upper())
    summary_table.add_row("Side", side.upper())
    summary_table.add_row("Order Type", order_type.upper())
    summary_table.add_row("Quantity", str(quantity))
    if price: summary_table.add_row("Limit Price", str(price))
    if stop_price: summary_table.add_row("Stop Price", str(stop_price))
    
    console.print(summary_table)

    rprint(f"[yellow]Sending request to Binance Futures Testnet...[/yellow]\n")

    # 3. Initialize Client and Execute
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
    
    try:
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
        
        # 4. Success Details
        success_msg = (
            f"[bold green]Success![/bold green] Order placed successfully.\n\n"
            f"[bold]Order ID:[/bold] {response.get('orderId')}\n"
            f"[bold]Status:[/bold] {response.get('status')}\n"
            f"[bold]Client Order ID:[/bold] {response.get('clientOrderId')}\n"
            f"[bold]Executed Qty:[/bold] {response.get('executedQty')}\n"
            f"[bold]Avg Price:[/bold] {response.get('avgPrice', 'N/A')}\n"
        )
        console.print(Panel(success_msg, border_style="green"))

    except BinanceBotError as e:
        # Handles both API validation and Server errors gracefully via custom bot exceptions
        console.print(Panel(f"[bold red]Order Execution Failed[/bold red]\n\n{str(e)}", border_style="red"))
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[bold red]An unexpected fatal error occurred:[/bold red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def interactive():
    """
    Start an interactive setup wizard to build your trade.
    """
    rprint(Panel.fit("[bold cyan]Welcome to Binance Futures Bot Interactive Maker[/bold cyan]", border_style="cyan"))
    
    symbol = Prompt.ask("Trading Pair", default="BTCUSDT").upper()
    side = Prompt.ask("Side", choices=["BUY", "SELL"], default="BUY")
    order_type = Prompt.ask("Order Type", choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP"], default="MARKET")
    
    quantity = FloatPrompt.ask(f"Quantity of {symbol} to trade")
    
    price = None
    stop_price = None
    
    if order_type in ["LIMIT", "STOP"]:
        price = FloatPrompt.ask("Limit Price")
    if order_type in ["STOP_MARKET", "STOP"]:
        stop_price = FloatPrompt.ask("Stop Price (Trigger)")
        
    rprint("\n")
    if Confirm.ask("Do you want to submit this order via the CLI logic?"):
        # We can just reuse the main `trade` command logic implicitly by calling it programmatically
        # But we need to use a clean function. I'll pass args explicitly to the trade context.
        pass
    else:
        rprint("[yellow]Order aborted.[/yellow]")
        raise typer.Exit()
    
    try:
        api_key, api_secret = extract_and_validate_keys()
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        
        rprint(f"\n[yellow]Sending request to Binance Futures Testnet...[/yellow]\n")
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
        
        success_msg = (
            f"[bold green]Success![/bold green] Order placed successfully.\n\n"
            f"[bold]Order ID:[/bold] {response.get('orderId')}\n"
            f"[bold]Status:[/bold] {response.get('status')}\n"
            f"[bold]Client Order ID:[/bold] {response.get('clientOrderId')}\n"
            f"[bold]Executed Qty:[/bold] {response.get('executedQty')}\n"
            f"[bold]Avg Price:[/bold] {response.get('avgPrice', 'N/A')}\n"
        )
        console.print(Panel(success_msg, border_style="green"))

    except BinanceBotError as e:
        console.print(Panel(f"[bold red]Order Execution Failed[/bold red]\n\n{str(e)}", border_style="red"))
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[bold red]An unexpected fatal error occurred:[/bold red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def ping():
    """
    Check if the Binance server is alive and API keys are valid (basic connection test).
    """
    api_key, api_secret = extract_and_validate_keys()
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
    
    try:
        rprint("[yellow]Pinging server...[/yellow]")
        client.ping()
        rprint("[bold green]Success![/bold green] Server is reachable.")
    except Exception as e:
        rprint(f"[bold red]Ping failed:[/bold red] {str(e)}")


if __name__ == "__main__":
    app()
