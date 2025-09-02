"""
Main FastAPI application for the calculator service.

Includes endpoints for health checks and performing calculations.
"""

from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from calculator.calculator import calculate
from core.logging import get_logger, setup_logging
from core.settings import settings

# Set up logging
setup_logging(settings.app.log_level)
logger = get_logger(__name__)


# Initialize FastAPI app
app = FastAPI(title=settings.app.name)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.app.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CalcRequest(BaseModel):
    """
    Request model for calculator endpoint.

    Attributes:
        a (float): Left operand.
        b (float): Right operand.
        op (Literal): Operation to perform, can be "+", "-", "*", or "/".
    """

    a: float = Field(..., description="Left operand")
    b: float = Field(..., description="Right operand")
    op: Literal["+", "-", "*", "/"] = Field(default="+", description="Operation")


class CalcResponse(BaseModel):
    """
    Response model for calculator endpoint.

    Attributes:
        result (float): Result of the calculation.
        expression (str): String representation of the calculation.
    """

    result: float
    expression: str


@app.get("/health")
async def health() -> dict:
    """
    Health check endpoint.

    Returns:
        dict: Status of the service.
    """
    # Log the health check request
    logger.debug("health check")

    # Return a simple status response
    return {"status": "ok"}


@app.post("/api/calc", response_model=CalcResponse)
async def calc_endpoint(req: CalcRequest, request: Request) -> CalcResponse:
    """
    Calculator endpoint to perform basic arithmetic operations.

    Args:
        req (CalcRequest): Request model containing operands and operation.
        request (Request): FastAPI request object for logging.

    Returns:
        CalcResponse: Response model containing the result and expression.

    Raises:
        HTTPException: If division by zero is attempted or if an unsupported operation is requested.
    """
    # Perform the calculation and handle potential errors
    try:
        res = calculate(req.a, req.b, req.op)
        logger.info(
            "request handled",
            method=request.method,
            path=str(request.url.path),
            a=req.a,
            op=req.op,
            b=req.b,
            res=res,
        )
        return CalcResponse(result=res, expression=f"{req.a} {req.op} {req.b}")

    # If division by zero or other calculation errors occur
    # log the error and raise an HTTP exception
    except ZeroDivisionError:
        logger.warning("division by zero", a=req.a, b=req.b)
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")  # noqa: B904

    # Catch any other exceptions, log them, and raise a generic HTTP exception
    except Exception as e:
        logger.exception("calculation error", error=str(e))
        raise HTTPException(status_code=400, detail="Unsupported operation")  # noqa: B904
