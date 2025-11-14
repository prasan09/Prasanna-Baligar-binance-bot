# src/utils/client.py
import os
from dotenv import load_dotenv, find_dotenv
try:
    from binance.um_futures import UMFutures
except Exception:
    UMFutures = None
from src.utils.logger import get_logger

log = get_logger(__name__)
dotenv_path = find_dotenv()
load_dotenv(dotenv_path, override=True)
log.info(f".env used: {dotenv_path}")

API_KEY = os.getenv("BINANCE_API_KEY") or ""
API_SECRET = os.getenv("BINANCE_API_SECRET") or ""
USE_TESTNET = os.getenv("USE_TESTNET", "true").lower() == "true"
FORCE_MOCK = os.getenv("FORCE_MOCK", "true").lower() == "true"
TESTNET_URL = "https://testnet.binancefuture.com"

class MockFuturesClient:
    def __init__(self):
        self._balance = [{"asset":"USDT","balance":"5000.0","withdrawAvailable":"5000.0"}]

    def balance(self):
        log.info("MockFuturesClient.balance() called")
        return self._balance

    def new_order(self, **kwargs):
        log.info(f"Mock new_order called with {kwargs}")
        return {"orderId": 12345, "status": "NEW", **kwargs}

def get_futures_client():
    if FORCE_MOCK:
        log.info("Using MockFuturesClient due to FORCE_MOCK.")
        return MockFuturesClient()
    if not API_KEY or not API_SECRET:
        log.info("API key/secret missing — falling back to MockFuturesClient.")
        return MockFuturesClient()
    if UMFutures is None:
        log.warning("UMFutures library not installed; falling back to mock.")
        return MockFuturesClient()
    try:
        if USE_TESTNET:
            return UMFutures(key=API_KEY, secret=API_SECRET, base_url=TESTNET_URL)
        return UMFutures(key=API_KEY, secret=API_SECRET)
    except Exception as e:
        log.error(f"Failed to create real client: {e}. Using mock.", exc_info=True)
        return MockFuturesClient()
