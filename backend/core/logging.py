"""
Logging utilities for the application.

Configures the logging settings and provides a logger instance using aiologger for asynchronous logging.
"""

from __future__ import annotations

import asyncio
import logging
import sys

from aiologger import Logger
from aiologger.handlers.streams import AsyncStreamHandler
from aiologger.formatters.base import Formatter


class InterceptHandler(logging.Handler):
    """
    A custom logging handler.

    Intercepts standard logging messages and redirects them to the aiologger logger.
    """

    def __init__(self, logger: Logger):
        super().__init__()
        self.logger = logger

    def emit(self, record: logging.LogRecord) -> None:
        """
        Emit a log record by converting it to an aiologger log message.

        Args:
            record (logging.LogRecord): The log record to emit.
        """
        # Map standard levels to aiologger levels
        level_map = {
            logging.DEBUG: "debug",
            logging.INFO: "info",
            logging.WARNING: "warning",
            logging.ERROR: "error",
            logging.CRITICAL: "critical",
        }
        level = level_map.get(record.levelno, "info")

        # Get the message
        message = record.getMessage()

        # Use asyncio to run the async log call
        asyncio.create_task(
            self.logger.log(level, message, extra={"exc_info": record.exc_info})
        )


async def setup_logger(level: str = "INFO") -> Logger:
    """
    Set up the logging configuration for the application asynchronously.

    Args:
        level (str): The logging level to set. Defaults to "INFO".

    Returns:
        Logger: The configured aiologger instance.
    """
    # Create aiologger instance
    logger = Logger(name="app_logger")

    # Set level
    logger.level = getattr(logging, level.upper())

    # Create formatter without colors
    formatter = Formatter(
        fmt="{asctime} | {levelname: <8} | {module}:{funcName}:{lineno} - {message}",
        datefmt="%Y-%m-%d %H:%M:%S.%f",
        style="{",
    )

    # Add async handler to stdout
    handler = AsyncStreamHandler(stream=sys.stdout, formatter=formatter)
    logger.add_handler(handler)

    # Set up standard logging to use the custom InterceptHandler
    intercept_handler = InterceptHandler(logger)
    logging.basicConfig(handlers=[intercept_handler], level=0, force=True)

    # Disable propagation for specific loggers
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi"):
        std_logger = logging.getLogger(name)
        std_logger.handlers = [intercept_handler]
        std_logger.propagate = False

    return logger


__all__ = ["setup_logger"]
