"""
oco.py
------
Simulated One-Cancels-the-Other (OCO) order module.
When the take-profit or stop-loss trigger is hit first,
the other order is automatically canceled.

Works with the mock client or real Binance UMFutures (same interface).
"""

from typing import Any, Dict
import argparse
import time
import random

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
    """Simulate current market price for mock mode."""
    mock_price = random.uniform(95000, 105000)
    log.info(f"Simulated market price for {symbol}: {mock_price}")
    return mock_price


def place_oco_order(
    symbol: str,
    side: str,
    take_profit: float,
    stop_loss: float,
    quantity: float,
) -> Dict[str, Any]:
    """
    Simulated OCO order:
      - For BUY: executes take-profit if price >= take_profit, or stop-loss if <= stop_loss.
      - For SELL: executes take-profit if price <= take_profit, or stop-loss if >= stop_loss.
    """
    symbol = validate_symbol(symbol)
    side_up = validate_side(side)
    take_profit = validate_price(take_profit)
    stop_loss = validate_price(stop_loss)
    quantity = validate_quantity(quantity)

    log.info(
        f"Placing OCO {side_up} for {symbol}: take_profit={take_profit}, stop_loss={stop_loss}, qty={quantity}"
    )

    client = get_futures_client()

    while True:
        current_price = simulate_market_price(symbol)

        # BUY OCO logic
        if side_up == "BUY":
            if current_price >= take_profit:
                log.info(f"TAKE-PROFIT hit at {current_price}. Executing BUY limit at {take_profit}.")
                result = client.new_order(
                    symbol=symbol, side=side_up, type="LIMIT", price=take_profit, quantity=quantity
                )
                log.info(f"OCO result: Take-Profit executed -> {result}")
                log.info("Stop-loss order cancelled automatically.")
                return {"executed": "take_profit", "details": result}
            elif current_price <= stop_loss:
                log.info(f"STOP-LOSS hit at {current_price}. Executing BUY limit at {stop_loss}.")
                result = client.new_order(
                    symbol=symbol, side=side_up, type="LIMIT", price=stop_loss, quantity=quantity
                )
                log.info(f"OCO result: Stop-Loss executed -> {result}")
                log.info("Take-profit order cancelled automatically.")
                return {"executed": "stop_loss", "details": result}

        # SELL OCO logic
        elif side_up == "SELL":
            if current_price <= take_profit:
                log.info(f"TAKE-PROFIT hit at {current_price}. Executing SELL limit at {take_profit}.")
                result = client.new_order(
                    symbol=symbol, side=side_up, type="LIMIT", price=take_profit, quantity=quantity
                )
                log.info(f"OCO result: Take-Profit executed -> {result}")
                log.info("Stop-loss order cancelled automatically.")
                return {"executed": "take_profit", "details": result}
            elif current_price >= stop_loss:
                log.info(f"STOP-LOSS hit at {current_price}. Executing SELL limit at {stop_loss}.")
                result = client.new_order(
                    symbol=symbol, side=side_up, type="LIMIT", price=stop_loss, quantity=quantity
                )
                log.info(f"OCO result: Stop-Loss executed -> {result}")
                log.info("Take-profit order cancelled automatically.")
                return {"executed": "stop_loss", "details": result}

        log.info(f"OCO pending... Current={current_price}, TP={take_profit}, SL={stop_loss}. Retrying in 2s...")
        time.sleep(2)


def _cli():
    parser = argparse.ArgumentParser(prog="oco", description="Simulate OCO order (mock safe).")
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument("--tp", required=True, type=float, help="Take-profit trigger price")
    parser.add_argument("--sl", required=True, type=float, help="Stop-loss trigger price")
    parser.add_argument("--qty", required=True, type=float, help="Order quantity")
    args = parser.parse_args()

    try:
        result = place_oco_order(args.symbol, args.side, args.tp, args.sl, args.qty)
        print("Final Result:")
        print(result)
    except Exception as e:
        print("Error executing OCO order:", e)


if __name__ == "__main__":
    _cli()
