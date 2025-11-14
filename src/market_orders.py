# D:\Binance_bot\src\market_orders.py
"""
market_orders.py - place MARKET orders using the (mockable) futures client.
"""
from typing import Any, Dict
import argparse

from src.utils.client import get_futures_client
from src.utils.logger import get_logger
from src.validators import validate_symbol, validate_side, validate_quantity

log = get_logger(__name__)


def place_market_order(symbol: str, side: str, quantity: float, reduce_only: bool = False) -> Dict[str, Any]:
    """
    Place a MARKET order.
    """
    # Validate inputs
    symbol = validate_symbol(symbol)
    side_up = validate_side(side)
    quantity = validate_quantity(quantity)

    log.info(f"Placing MARKET {side_up} order: {symbol} qty={quantity} reduce_only={reduce_only}")

    # --- THIS LINE MUST EXIST ---
    client = get_futures_client()

    try:
        order_params = {
            "symbol": symbol,
            "side": side_up,
            "type": "MARKET",
            "quantity": float(quantity),
            "reduceOnly": reduce_only,
        }

        # call client
        result = client.new_order(**order_params)
        log.info(f"Order placed successfully: {result}")
        return result

    except Exception as e:
        log.error(f"Failed to place market order: {e}", exc_info=True)
        raise


def _cli():
    parser = argparse.ArgumentParser(prog="market_orders", description="Place a market order (test/mock safe).")
    parser.add_argument("--symbol", required=True, help="Symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    parser.add_argument("--qty", required=True, type=float, help="Quantity (contracts/coins)")
    parser.add_argument("--reduce-only", action="store_true", help="Set reduceOnly flag on order")
    args = parser.parse_args()

    try:
        resp = place_market_order(args.symbol, args.side, args.qty, reduce_only=args.reduce_only)
        print("Order response:")
        print(resp)
    except Exception as e:
        print("Error placing order:", e)


if __name__ == "__main__":
    _cli()
