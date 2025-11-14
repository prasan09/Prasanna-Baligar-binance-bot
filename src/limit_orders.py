"""
limit_orders.py

Place LIMIT orders (works with mock or real UMFutures).

Functions:
  - place_limit_order(symbol, side, price, quantity, time_in_force="GTC", reduce_only=False)
CLI:
  python -m src.limit_orders --symbol BTCUSDT --side BUY --price 104000 --qty 0.001
"""

from typing import Any, Dict
import argparse

from src.utils.client import get_futures_client
from src.utils.logger import get_logger
from src.validators import validate_symbol, validate_side, validate_quantity

log = get_logger(__name__)


def validate_price(price) -> float:
    try:
        p = float(price)
        if p <= 0:
            raise ValueError
        return p
    except Exception:
        raise ValueError("price must be a positive number (e.g., 104000)")


def place_limit_order(
    symbol: str,
    side: str,
    price: float,
    quantity: float,
    time_in_force: str = "GTC",
    reduce_only: bool = False,
) -> Dict[str, Any]:
    """
    Place a LIMIT order.

    - time_in_force: "GTC" (Good Till Cancel), "IOC", or "FOK"
    """
    # validate inputs
    symbol = validate_symbol(symbol)
    side_up = validate_side(side)
    price = validate_price(price)
    quantity = validate_quantity(quantity)
    tif = str(time_in_force).upper()
    if tif not in ("GTC", "IOC", "FOK"):
        raise ValueError("time_in_force must be one of GTC, IOC, FOK")

    log.info(f"Placing LIMIT {side_up} order: {symbol} price={price} qty={quantity} tif={tif} reduce_only={reduce_only}")

    client = get_futures_client()

    order_params = {
        "symbol": symbol,
        "side": side_up,
        "type": "LIMIT",
        "price": float(price),
        "quantity": float(quantity),
        "timeInForce": tif,
        "reduceOnly": reduce_only,
    }

    try:
        result = client.new_order(**order_params)
        log.info(f"Limit order placed successfully: {result}")
        return result
    except Exception as e:
        log.error(f"Failed to place limit order: {e}", exc_info=True)
        raise


def _cli():
    parser = argparse.ArgumentParser(prog="limit_orders", description="Place a LIMIT order (mock-safe).")
    parser.add_argument("--symbol", required=True, help="Symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    parser.add_argument("--price", required=True, type=float, help="Limit price")
    parser.add_argument("--qty", required=True, type=float, help="Quantity")
    parser.add_argument("--tif", default="GTC", choices=["GTC", "IOC", "FOK"], help="Time in force (GTC/IOC/FOK)")
    parser.add_argument("--reduce-only", action="store_true", help="Set reduceOnly on order")
    args = parser.parse_args()

    try:
        resp = place_limit_order(
            args.symbol, args.side, args.price, args.qty, time_in_force=args.tif, reduce_only=args.reduce_only
        )
        print("Order response:")
        print(resp)
    except Exception as e:
        print("Error placing limit order:", e)


if __name__ == "__main__":
    _cli()
