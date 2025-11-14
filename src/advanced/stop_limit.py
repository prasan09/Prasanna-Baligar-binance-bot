"""
stop_limit.py
-------------
Simulated Stop-Limit order module (works with mock or real UMFutures).

Logic:
  - If current_price >= stop_price (for BUY) or <= stop_price (for SELL),
    then automatically place a LIMIT order at the given limit_price.
"""

from typing import Any, Dict
import argparse
import time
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
        raise ValueError("Price must be a positive number (e.g., 104000)")


def simulate_market_price(symbol: str) -> float:
    """
    Simulate current market price (mock only).
    In real-world, you’d fetch this using client.ticker_price(symbol=symbol)
    """
    import random
    mock_price = random.uniform(95000, 105000)
    log.info(f"Simulated market price for {symbol}: {mock_price}")
    return mock_price


def place_stop_limit_order(
    symbol: str,
    side: str,
    stop_price: float,
    limit_price: float,
    quantity: float,
    reduce_only: bool = False,
) -> Dict[str, Any]:
    """
    Simulate a Stop-Limit order.

    When stop_price is hit (based on simulated price),
    automatically places a LIMIT order.
    """

    # Validate inputs
    symbol = validate_symbol(symbol)
    side_up = validate_side(side)
    stop_price = validate_price(stop_price)
    limit_price = validate_price(limit_price)
    quantity = validate_quantity(quantity)

    log.info(
        f"Placing STOP-LIMIT {side_up} for {symbol}: stop={stop_price}, limit={limit_price}, qty={quantity}, reduce_only={reduce_only}"
    )

    client = get_futures_client()

    # --- Simulate waiting for stop trigger ---
    while True:
        current_price = simulate_market_price(symbol)
        if (side_up == "BUY" and current_price >= stop_price) or (
            side_up == "SELL" and current_price <= stop_price
        ):
            log.info(f"STOP price triggered at {current_price}! Placing LIMIT order now.")
            order_params = {
                "symbol": symbol,
                "side": side_up,
                "type": "LIMIT",
                "price": float(limit_price),
                "quantity": float(quantity),
                "timeInForce": "GTC",
                "reduceOnly": reduce_only,
            }
            result = client.new_order(**order_params)
            log.info(f"Stop-Limit order executed: {result}")
            return result

        log.info(f"Stop not yet hit. Current={current_price}, Target={stop_price}. Retrying in 2s...")
        time.sleep(2)


def _cli():
    parser = argparse.ArgumentParser(
        prog="stop_limit", description="Simulate a Stop-Limit order (mock or real)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument("--stop", required=True, type=float, help="Stop trigger price")
    parser.add_argument("--limit", required=True, type=float, help="Limit order price")
    parser.add_argument("--qty", required=True, type=float, help="Quantity (contracts)")
    parser.add_argument("--reduce-only", action="store_true", help="Set reduceOnly flag")
    args = parser.parse_args()

    try:
        result = place_stop_limit_order(
            args.symbol, args.side, args.stop, args.limit, args.qty, reduce_only=args.reduce_only
        )
        print("Final Result:")
        print(result)
    except Exception as e:
        print("Error executing Stop-Limit order:", e)


if __name__ == "__main__":
    _cli()
