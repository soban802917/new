import logging
import sys
from logging.handlers import RotatingFileHandler

def setup_logging():
    """
    Configures logging for the entire application.
    Logs to a rotating file (app.log) and to the console.
    """
    log_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create a file handler that rotates logs
    file_handler = RotatingFileHandler(
        'app.log', maxBytes=5*1024*1024, backupCount=2 # 5MB per file, 2 backups
    )
    file_handler.setFormatter(log_formatter)
    file_handler.setLevel(logging.INFO)

    # Create a console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_formatter)
    console_handler.setLevel(logging.INFO)

    # Get the root logger and add the handlers
    # We configure the root logger so that any logger created via logging.getLogger(name)
    # will inherit this configuration.
    logging.basicConfig(
        level=logging.INFO,
        handlers=[file_handler, console_handler]
    )

    logging.info("Logging configured.")
