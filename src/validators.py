"""
validators.py
---------------
Handles input validation for trading commands.
Used by market_orders.py and other order modules.
"""

def validate_symbol(symbol: str) -> str:
    """Ensure the symbol is uppercase and non-empty (e.g., BTCUSDT)."""
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol must be a non-empty string.")
    return symbol.upper()


def validate_side(side: str) -> str:
    """Validate trade side."""
    side_up = str(side).upper()
    if side_up not in ("BUY", "SELL"):
        raise ValueError("Side must be either 'BUY' or 'SELL'.")
    return side_up


def validate_quantity(qty: float) -> float:
    """Ensure quantity is a positive number."""
    try:
        q = float(qty)
        if q <= 0:
            raise ValueError
        return q
    except Exception:
        raise ValueError("Quantity must be a positive number (e.g., 0.001).")
