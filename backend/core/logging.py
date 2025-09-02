"""
Logging utilities for the application.

Configures the logging settings and provides a logger instance.
"""

from __future__ import annotations

import logging
import sys

from loguru import _Logger
from loguru import logger as _logger


class InterceptHandler(logging.Handler):
    """
    A custom logging handler.

    Intercepts standard logging messages and redirects them to the loguru logger.
    """

    def emit(self, record: logging.LogRecord) -> None:
        """
        Emit a log record by converting it to a Loguru log message.

        Args:
            record (logging.LogRecord): The log record to emit.

        Raises:
            KeyError: If the log level is not recognized.
            AttributeError: If the record does not have the expected attributes.
            Exception: For any other unexpected errors during logging.
        """
        # Get the level of the record, defaulting to the numeric level if not found
        try:
            level = _logger.level(record.levelname).name

        # If the level is not found, use the numeric level directly
        except KeyError:
            level = record.levelno

        # Get the current frame and adjust the depth to skip this handler's frame
        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back  # type: ignore
            depth += 1

        # Log the message using Loguru, passing the level and the message
        _logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def setup_logging(level: str = "INFO") -> None:
    """
    Set up the logging configuration for the application.

    Args:
        level (str): The logging level to set. Defaults to "INFO".
    """
    # Remove any existing handlers from the loguru logger
    _logger.remove()

    # Add a new handler to log to stdout with the specified level and format
    _logger.add(
        sys.stdout,
        colorize=True,
        backtrace=False,
        diagnose=False,
        level=level.upper(),
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{module}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
    )

    # Set up the standard logging to use the custom InterceptHandler
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    # Disable propagation for specific loggers to prevent duplicate logs
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi"):
        logging.getLogger(name).handlers = [InterceptHandler()]
        logging.getLogger(name).propagate = False


def get_logger(module_name: str) -> _Logger:
    """
    Get a logger instance for the specified module.

    Args:
        module_name (str): The name of the module for which to get the logger.
    """
    return _logger.bind(module=module_name)


__all__ = ["get_logger", "setup_logging"]
