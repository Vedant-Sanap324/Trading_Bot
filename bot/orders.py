"""Order placement logic for Binance Futures Testnet."""

from typing import Optional, Dict, Any

from .client import BinanceFuturesClient, BinanceClientError
from .logging_config import setup_logger

logger = setup_logger("orders")


def _format_order_summary(order: Dict[str, Any]) -> str:
    lines = [
        "=" * 50,
        "         ORDER RESPONSE",
        "=" * 50,
        f"  Order ID     : {order.get('orderId', 'N/A')}",
        f"  Symbol       : {order.get('symbol', 'N/A')}",
        f"  Side         : {order.get('side', 'N/A')}",
        f"  Type         : {order.get('type', 'N/A')}",
        f"  Status       : {order.get('status', 'N/A')}",
        f"  Orig Qty     : {order.get('origQty', 'N/A')}",
        f"  Executed Qty : {order.get('executedQty', '0')}",
        f"  Avg Price    : {order.get('avgPrice', 'N/A')}",
        f"  Price        : {order.get('price', 'N/A')}",
        f"  Time in Force: {order.get('timeInForce', 'N/A')}",
        "=" * 50,
    ]
    return "\n".join(lines)


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """Place a MARKET order."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }
    logger.info(f"Placing MARKET order | symbol={symbol} side={side} qty={quantity}")
    print(f"\n  Request  : MARKET {side} {quantity} {symbol}")

    try:
        order = client.place_order(**params)
        logger.info(f"MARKET order placed | orderId={order.get('orderId')} status={order.get('status')}")
        print(_format_order_summary(order))
        print(f"\n  ✅ SUCCESS — Order {order.get('orderId')} placed successfully!\n")
        return order
    except BinanceClientError as e:
        logger.error(f"Failed to place MARKET order: {e}")
        print(f"\n  ❌ FAILED — {e}\n")
        raise


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """Place a LIMIT order."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }
    logger.info(
        f"Placing LIMIT order | symbol={symbol} side={side} qty={quantity} price={price} tif={time_in_force}"
    )
    print(f"\n  Request  : LIMIT {side} {quantity} {symbol} @ {price} (TIF: {time_in_force})")

    try:
        order = client.place_order(**params)
        logger.info(f"LIMIT order placed | orderId={order.get('orderId')} status={order.get('status')}")
        print(_format_order_summary(order))
        print(f"\n  ✅ SUCCESS — Order {order.get('orderId')} placed successfully!\n")
        return order
    except BinanceClientError as e:
        logger.error(f"Failed to place LIMIT order: {e}")
        print(f"\n  ❌ FAILED — {e}\n")
        raise


def place_stop_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> Dict[str, Any]:
    """Place a STOP_MARKET order (bonus order type)."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
        "closePosition": "false",
    }
    logger.info(
        f"Placing STOP_MARKET order | symbol={symbol} side={side} qty={quantity} stopPrice={stop_price}"
    )
    print(f"\n  Request  : STOP_MARKET {side} {quantity} {symbol} @ stopPrice {stop_price}")

    try:
        order = client.place_order(**params)
        logger.info(f"STOP_MARKET order placed | orderId={order.get('orderId')} status={order.get('status')}")
        print(_format_order_summary(order))
        print(f"\n  ✅ SUCCESS — Order {order.get('orderId')} placed successfully!\n")
        return order
    except BinanceClientError as e:
        logger.error(f"Failed to place STOP_MARKET order: {e}")
        print(f"\n  ❌ FAILED — {e}\n")
        raise
