from fastapi import HTTPException, status


# ---------------------------------------------------------------------------
# HTTP exceptions (raised directly from routes / dependencies)
# ---------------------------------------------------------------------------


class InvalidCredentialsError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")


class AuthenticationRequiredError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )


class InvalidTokenError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


class UserNotFoundError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")


# ---------------------------------------------------------------------------
# Service-layer exceptions (mapped to HTTP responses by global handlers)
# ---------------------------------------------------------------------------


class BicycleNotFoundError(Exception):
    """Raised when a bicycle does not exist."""


class BicycleForbiddenError(Exception):
    """Raised when a user cannot access a bicycle."""


class PartNotFoundError(Exception):
    """Raised when a part does not exist."""


class PartForbiddenError(Exception):
    """Raised when a user cannot access a part."""


class InvalidQuantityError(Exception):
    """Raised when part quantity is invalid."""


class InvalidStageError(Exception):
    """Raised when a part stage is invalid."""


class PartAlreadyCompletedError(Exception):
    """Raised when attempting to progress an already completed part."""
