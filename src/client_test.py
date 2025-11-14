from src.utils.client import get_futures_client
from src.utils.logger import get_logger



log = get_logger(__name__)

def main():
    client = get_futures_client()
    try:
        result = client.balance()
        log.info("✅ Client connected successfully!")
        log.info(f"Balance result: {result}")
    except Exception as e:
        log.error(f"❌ Error connecting: {e}", exc_info=True)

if __name__ == "__main__":
    main()
