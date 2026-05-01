# Binance Futures Testnet — Trading Bot

A clean, production-style Python CLI app that places **Market**, **Limit**, and **Stop-Market** orders on the Binance Futures Testnet (USDT-M). Built with structured code, file-based logging, and thorough input validation.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # Structured logging setup
├── cli.py                 # CLI entry point (argparse)
├── logs/
│   └── trading_bot_YYYYMMDD.log
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Prerequisites

- Python 3.8 or higher
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account

### 2. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in (GitHub account supported)
3. Navigate to **API Key** section and generate a key pair
4. Copy your **API Key** and **Secret Key**

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables

```bash
export BINANCE_TESTNET_API_KEY=your_api_key_here
export BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

> **Windows (PowerShell):**
> ```powershell
> $env:BINANCE_TESTNET_API_KEY="your_api_key_here"
> $env:BINANCE_TESTNET_API_SECRET="your_api_secret_here"
> ```

---

## How to Run

### Place a MARKET Order

```bash
# Buy 0.001 BTC at market price
python cli.py market --symbol BTCUSDT --side BUY --quantity 0.001

# Sell 0.01 ETH at market price
python cli.py market --symbol ETHUSDT --side SELL --quantity 0.01
```

### Place a LIMIT Order

```bash
# Sell 0.001 BTC when price reaches $97,000
python cli.py limit --symbol BTCUSDT --side SELL --quantity 0.001 --price 97000

# Buy 0.002 BTC with limit at $90,000 (IOC time-in-force)
python cli.py limit --symbol BTCUSDT --side BUY --quantity 0.002 --price 90000 --time-in-force IOC
```

### Place a STOP_MARKET Order (Bonus)

```bash
# Sell 0.01 ETH if price drops to $3,200
python cli.py stop --symbol ETHUSDT --side SELL --quantity 0.01 --stop-price 3200
```

### Help

```bash
python cli.py --help
python cli.py market --help
python cli.py limit --help
python cli.py stop --help
```

---

## Example Output

```
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  —  Trading Bot    ║
╚══════════════════════════════════════════════╝

  Connecting to Binance Futures Testnet...
  ✅ Connected.

  Request  : MARKET BUY 0.001 BTCUSDT

==================================================
         ORDER RESPONSE
==================================================
  Order ID     : 4523761890
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.001
  Executed Qty : 0.001
  Avg Price    : 94321.50000
  Price        : 0
  Time in Force: GTC
==================================================

  ✅ SUCCESS — Order 4523761890 placed successfully!
```

---

## Logging

All API requests, responses, and errors are logged to:

```
logs/trading_bot_YYYYMMDD.log
```

- **DEBUG** level in file — full request/response detail
- **INFO** level on console — clean order summaries
- **ERROR** entries for validation failures and API errors

---

## Assumptions

- All orders target **USDT-M** Futures (linear contracts) on Testnet.
- API key and secret are provided via **environment variables** (not hard-coded) for security.
- `STOP_MARKET` orders require an open position or sufficient testnet margin.
- The bot places single orders per invocation; no loop / live-data feed.
- `timeInForce` for LIMIT defaults to `GTC` (Good Till Cancelled).

---

## Bonus Feature

**Stop-Market orders** are supported via the `stop` subcommand, providing a third order type beyond the required MARKET and LIMIT orders.

---

## Dependencies

| Package  | Purpose                        |
|----------|-------------------------------|
| requests | HTTP REST calls to Binance API |

No Binance SDK required — all API calls are direct REST with HMAC-SHA256 signing.
