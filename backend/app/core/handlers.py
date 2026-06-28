from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    BicycleForbiddenError,
    BicycleNotFoundError,
    InvalidQuantityError,
    InvalidStageError,
    PartAlreadyCompletedError,
    PartForbiddenError,
    PartNotFoundError,
)
from app.core.logger import logger

_EXCEPTION_RESPONSES: dict[type[Exception], tuple[int, str]] = {
    BicycleNotFoundError: (404, "Bicycle not found"),
    BicycleForbiddenError: (403, "Access denied"),
    PartNotFoundError: (404, "Part not found"),
    PartForbiddenError: (403, "Access denied"),
    InvalidQuantityError: (400, "Quantity must be greater than zero"),
    InvalidStageError: (400, "Invalid part stage"),
    PartAlreadyCompletedError: (400, "Part is already completed"),
}


def _make_handler(status_code: int, detail: str):
    async def handler(request: Request, exc: Exception) -> JSONResponse:
        logger.warning(
            "Handled %s on %s %s: %s",
            type(exc).__name__,
            request.method,
            request.url.path,
            detail,
        )
        return JSONResponse(status_code=status_code, content={"detail": detail})

    return handler


def register_exception_handlers(app: FastAPI) -> None:
    for exc_type, (status_code, detail) in _EXCEPTION_RESPONSES.items():
        app.exception_handler(exc_type)(_make_handler(status_code, detail))
