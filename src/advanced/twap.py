"""
twap.py
-------
Simulated Time-Weighted Average Price (TWAP) strategy.

Breaks a large order into smaller chunks that execute at
regular time intervals to reduce market impact.

Works seamlessly with the mock or real UMFutures client.
"""

import time
import argparse
from typing import Any, Dict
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


def place_twap_order(
    symbol: str,
    side: str,
    total_quantity: float,
    num_slices: int,
    delay_seconds: int,
    price: float = None,
) -> Dict[str, Any]:
    """
    Execute a TWAP order by dividing a total quantity into smaller chunks
    executed one by one at equal time intervals.
    """
    symbol = validate_symbol(symbol)
    side_up = validate_side(side)
    total_quantity = validate_quantity(total_quantity)

    if num_slices <= 0:
        raise ValueError("num_slices must be > 0")
    if delay_seconds < 0:
        raise ValueError("delay_seconds must be >= 0")

    qty_per_order = round(total_quantity / num_slices, 6)
    log.info(
        f"Placing TWAP {side_up} for {symbol}: total_qty={total_quantity}, "
        f"slices={num_slices}, delay={delay_seconds}s, qty_per_order={qty_per_order}"
    )

    client = get_futures_client()
    results = []

    for i in range(num_slices):
        log.info(f"Executing slice {i+1}/{num_slices} ...")
        order_params = {
            "symbol": symbol,
            "side": side_up,
            "type": "MARKET" if price is None else "LIMIT",
            "quantity": qty_per_order,
        }
        if price:
            order_params["price"] = float(price)
        result = client.new_order(**order_params)
        log.info(f"Slice {i+1} executed: {result}")
        results.append(result)

        if i < num_slices - 1:
            log.info(f"Waiting {delay_seconds} seconds before next slice...")
            time.sleep(delay_seconds)

    log.info(f"✅ TWAP order complete: {len(results)} slices executed.")
    return {"executed_slices": len(results), "orders": results}


def _cli():
    parser = argparse.ArgumentParser(
        prog="twap",
        description="Simulate TWAP (Time-Weighted Average Price) orders.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument("--qty", required=True, type=float, help="Total quantity")
    parser.add_argument("--slices", required=True, type=int, help="Number of slices")
    parser.add_argument("--delay", default=2, type=int, help="Delay between slices (seconds)")
    parser.add_argument("--price", default=None, type=float, help="Limit price (optional)")
    args = parser.parse_args()

    try:
        result = place_twap_order(
            args.symbol,
            args.side,
            args.qty,
            args.slices,
            args.delay,
            price=args.price,
        )
        print("Final TWAP result:")
        print(result)
    except Exception as e:
        print("Error executing TWAP:", e)


if __name__ == "__main__":
    _cli()
