import os
import click
from typing import Optional
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from bot import BasicBot

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

@click.group()
@click.option('--testnet/--live', default=True, help='Use testnet or live environment')
@click.pass_context
def cli(ctx, testnet):
    """Binance Futures Trading Bot CLI"""
    # Load API keys from environment variables
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        console.print("[bold red]Error:[/] BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file")
        raise click.Abort()
    
    # Initialize the bot and store it in the context
    ctx.ensure_object(dict)
    ctx.obj['bot'] = BasicBot(api_key, api_secret, testnet=testnet)

@cli.command()
@click.argument('symbol', type=str.upper)
@click.argument('side', type=click.Choice(['buy', 'sell'], case_sensitive=False))
@click.argument('quantity', type=float)
@click.option('--order-type', type=click.Choice(['market', 'limit', 'stop'], case_sensitive=False), 
              default='market', help='Order type (default: market)')
@click.option('--price', type=float, help='Price (required for limit and stop orders)')
@click.option('--stop-price', type=float, help='Stop price (required for stop orders)')
@click.option('--time-in-force', type=click.Choice(['GTC', 'IOC', 'FOK', 'GTX']), 
              default='GTC', help='Time in force (default: GTC)')
@click.pass_context
def order(ctx, symbol: str, side: str, quantity: float, order_type: str, 
         price: Optional[float], stop_price: Optional[float], time_in_force: str):
    """Place a new order"""
    bot = ctx.obj['bot']
    side = side.upper()
    order_type = order_type.upper()
    
    try:
        if order_type == 'MARKET':
            result = bot.place_order(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=quantity
            )
        elif order_type == 'LIMIT':
            if price is None:
                console.print("[bold red]Error:[/] --price is required for limit orders")
                return
            result = bot.place_order(
                symbol=symbol,
                side=side,
                order_type='LIMIT',
                quantity=quantity,
                price=price,
                time_in_force=time_in_force
            )
        elif order_type == 'STOP':
            if price is None or stop_price is None:
                console.print("[bold red]Error:[/] --price and --stop-price are required for stop orders")
                return
            result = bot.place_stop_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
                time_in_force=time_in_force
            )
        
        # Display order result
        display_order_result(result)
        
    except Exception as e:
        console.print(f"[bold red]Error:[/] {str(e)}")

@cli.command()
@click.argument('symbol', type=str.upper)
@click.argument('order_id', type=str)
@click.pass_context
def status(ctx, symbol: str, order_id: str):
    """Check order status"""
    bot = ctx.obj['bot']
    
    try:
        result = bot.get_order_status(symbol, order_id)
        display_order_result(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/] {str(e)}")

@cli.command()
@click.argument('symbol', type=str.upper)
@click.argument('order_id', type=str)
@click.pass_context
def cancel(ctx, symbol: str, order_id: str):
    """Cancel an order"""
    bot = ctx.obj['bot']
    
    try:
        result = bot.cancel_order(symbol, order_id)
        console.print("[bold green]Order canceled:[/]")
        display_order_result(result)
    except Exception as e:
        console.print(f"[bold red]Error:[/] {str(e)}")

@cli.command()
@click.argument('asset', type=str.upper, default='USDT')
@click.pass_context
def balance(ctx, asset: str):
    """Check account balance"""
    bot = ctx.obj['bot']
    
    try:
        balance = bot.get_account_balance(asset)
        table = Table(title=f"{asset} Balance")
        table.add_column("Asset", justify="right", style="cyan", no_wrap=True)
        table.add_column("Balance", style="magenta")
        table.add_column("Available", style="green")
        table.add_column("Unrealized PnL", style="yellow")
        
        table.add_row(
            balance['asset'],
            f"{balance['balance']:,.8f}",
            f"{balance['available']:,.8f}",
            f"{balance['unrealized_pnl']:+,.8f}"
        )
        
        console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/] {str(e)}")

def display_order_result(result: dict):
    """Display order result in a formatted table"""
    table = Table(title="Order Details")
    
    # Define columns
    table.add_column("Field", style="cyan", no_wrap=True)
    table.add_column("Value", style="green")
    
    # Add rows for each key-value pair
    for key, value in result.items():
        table.add_row(str(key), str(value))
    
    console.print(table)

if __name__ == '__main__':
    cli()
