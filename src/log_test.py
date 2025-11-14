from utils.logger import get_logger

log = get_logger(__name__)

def main():
    log.info("Hello from log_test! This is a sample info message.")
    log.error("This is a sample error message (for testing).")

if __name__ == "__main__":
    main()
