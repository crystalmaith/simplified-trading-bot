# Binance Futures Trading Bot

A command-line trading bot for Binance Futures Testnet that allows you to place market, limit, and stop-limit orders.

## Prerequisites

- Python 3.7+
- Binance Testnet account
- API credentials (API key and secret)

## Setup

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your Binance API credentials:
   ```
   cp .env.example .env
   ```
   Edit the `.env` file and add your Binance Testnet API key and secret.

## Usage

### Commands

```
Usage: cli.py [OPTIONS] COMMAND [ARGS]...

  Binance Futures Trading Bot CLI

Options:
  --testnet / --live  Use testnet or live environment  [default: testnet]
  --help              Show this message and exit.

Commands:
  balance  Check account balance
  cancel   Cancel an order
  order    Place a new order
  status   Check order status
```

### Examples

1. Place a market order:
   ```
   python cli.py order BTCUSDT buy 0.001 --order-type market
   ```

2. Place a limit order:
   ```
   python cli.py order BTCUSDT buy 0.001 --order-type limit --price 50000
   ```

3. Place a stop-limit order:
   ```
   python cli.py order BTCUSDT buy 0.001 --order-type stop --price 50000 --stop-price 51000
   ```

4. Check order status:
   ```
   python cli.py status BTCUSDT 123456789
   ```

5. Cancel an order:
   ```
   python cli.py cancel BTCUSDT 123456789
   ```

6. Check account balance:
   ```
   python cli.py balance USDT
   ```

## Features

- Support for market, limit, and stop-limit orders
- Real-time order status checking
- Account balance monitoring
- Comprehensive error handling and logging
- Colorful console output using Rich
- Configurable for both testnet and live trading

## Logging

All API requests, responses, and errors are logged to `trading_bot.log` in the project directory.

## Note

- This bot is configured to use Binance Futures Testnet by default.
- Always test with small amounts first.
- The bot includes basic error handling but use at your own risk.
