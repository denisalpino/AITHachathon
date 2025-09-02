"""
Core logic for the calculator service.

Defines the supported operations and the calculation function.
"""

from __future__ import annotations

from enum import Enum

from core.logging import get_logger

# Get a logger for this module
logger = get_logger(__name__)


class Operation(str, Enum):
    """Enum representing the supported arithmetic operations."""

    add = "+"
    sub = "-"
    mul = "*"
    div = "/"


def calculate(a: float, b: float, op: Operation) -> float:
    """
    Perform a calculation based on the provided operation.

    Args:
        a (float): The first operand.
        b (float): The second operand.
        op (Operation): The operation to perform.

    Returns:
        float: The result of the calculation.

    Raises:
        ZeroDivisionError: If division by zero is attempted.
        ValueError: If an unsupported operation is provided.
    """
    # Log the start of the calculation
    logger.debug("Starting calculation: {a} {op} {b}", a=a, op=op, b=b)

    # Perform the calculation based on the operation
    if op == Operation.add:
        return a + b
    if op == Operation.sub:
        return a - b
    if op == Operation.mul:
        return a * b
    if op == Operation.div:
        if b == 0:
            logger.error("Division by zero attempted", a=a, b=b)
            raise ZeroDivisionError("Division by zero")
        return a / b

    # If the operation is not recognized, log an error and raise an exception
    logger.error("Unsupported operation: {op}", op=op)
    raise ValueError(f"Unsupported operation: {op}")
