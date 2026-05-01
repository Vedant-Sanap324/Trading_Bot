#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  python cli.py market --symbol BTCUSDT --side BUY --quantity 0.001
  python cli.py limit  --symbol BTCUSDT --side SELL --quantity 0.001 --price 70000
  python cli.py stop   --symbol BTCUSDT --side SELL --quantity 0.001 --stop-price 60000
"""

import argparse
import os
import sys

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import place_limit_order, place_market_order, place_stop_market_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("cli")

BANNER = r"""
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  —  Trading Bot    ║
╚══════════════════════════════════════════════╝
"""


def get_credentials():
    api_key = os.getenv("BINANCE_TESTNET_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n  ⚠️  API credentials not found in environment variables.")
        print("  Set them with:")
        print("    export BINANCE_TESTNET_API_KEY=your_key")
        print("    export BINANCE_TESTNET_API_SECRET=your_secret\n")
        sys.exit(1)

    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    sub = parser.add_subparsers(dest="command", required=True, help="Order type")

    # ---------- MARKET ----------
    market = sub.add_parser("market", help="Place a MARKET order")
    market.add_argument("--symbol",   required=True, help="Trading pair, e.g. BTCUSDT")
    market.add_argument("--side",     required=True, help="BUY or SELL")
    market.add_argument("--quantity", required=True, help="Order quantity")

    # ---------- LIMIT ----------
    limit = sub.add_parser("limit", help="Place a LIMIT order")
    limit.add_argument("--symbol",        required=True, help="Trading pair, e.g. BTCUSDT")
    limit.add_argument("--side",          required=True, help="BUY or SELL")
    limit.add_argument("--quantity",      required=True, help="Order quantity")
    limit.add_argument("--price",         required=True, help="Limit price")
    limit.add_argument("--time-in-force", default="GTC",
                       choices=["GTC", "IOC", "FOK", "GTX"],
                       help="Time in force (default: GTC)")

    # ---------- STOP (BONUS) ----------
    stop = sub.add_parser("stop", help="Place a STOP_MARKET order (bonus)")
    stop.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    stop.add_argument("--side",       required=True, help="BUY or SELL")
    stop.add_argument("--quantity",   required=True, help="Order quantity")
    stop.add_argument("--stop-price", required=True, help="Trigger price for stop order")

    return parser


def main():
    print(BANNER)
    parser = build_parser()
    args = parser.parse_args()

    # ── Validate inputs ──────────────────────────────────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)

        if args.command == "market":
            quantity = validate_quantity(args.quantity)

        elif args.command == "limit":
            quantity = validate_quantity(args.quantity)
            price = validate_price(args.price)

        elif args.command == "stop":
            quantity = validate_quantity(args.quantity)
            stop_price = validate_stop_price(args.stop_price)

    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n  ❌ Validation error: {e}\n")
        sys.exit(1)

    logger.info(f"Command received: {args.command.upper()} | symbol={symbol} side={side}")

    # ── Connect to Binance ───────────────────────────────────────────────────
    api_key, api_secret = get_credentials()
    client = BinanceFuturesClient(api_key, api_secret)

    print("  Connecting to Binance Futures Testnet...")
    if not client.ping():
        print("  ❌ Cannot reach Binance Testnet. Check your network.\n")
        sys.exit(1)
    print("  ✅ Connected.\n")

    # ── Place the order ──────────────────────────────────────────────────────
    try:
        if args.command == "market":
            place_market_order(client, symbol, side, quantity)

        elif args.command == "limit":
            place_limit_order(client, symbol, side, quantity, price,
                              time_in_force=args.time_in_force)

        elif args.command == "stop":
            place_stop_market_order(client, symbol, side, quantity, stop_price)

    except BinanceClientError:
        sys.exit(1)


if __name__ == "__main__":
    main()
