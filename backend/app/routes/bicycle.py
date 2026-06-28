from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, get_db
from app.core.logger import logger
from app.models.user import User
from app.schemas.bicycle import BicycleCreate, BicycleDetailResponse, BicycleResponse
from app.services.bicycle_service import create_bicycle, get_bicycle_by_id, get_bicycles

router = APIRouter(prefix="/bicycles", tags=["Bicycles"])


@router.post(
    "",
    response_model=BicycleDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create bicycle",
    description=(
        "Creates a bicycle and automatically creates Body, Wheel, and Handle parts "
        "in the Procurement stage."
    ),
    responses={
        201: {"description": "Bicycle created with default parts"},
        401: {"description": "Authentication required"},
    },
)
def create(
    payload: BicycleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return create_bicycle(db, name=payload.name, user_id=current_user.id)


@router.get(
    "",
    response_model=list[BicycleResponse],
    summary="List bicycles",
    description="Returns all bicycles owned by the authenticated user.",
    responses={
        401: {"description": "Authentication required"},
    },
)
def list_bicycles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[dict]:
    bicycles = get_bicycles(db, user_id=current_user.id)
    logger.info("Listed bicycles for user_id=%s count=%s", current_user.id, len(bicycles))
    return bicycles


@router.get(
    "/{bicycle_id}",
    response_model=BicycleDetailResponse,
    summary="Get bicycle details",
    description="Returns a single bicycle with all parts and derived status.",
    responses={
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
        404: {"description": "Bicycle not found"},
    },
)
def detail(
    bicycle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return get_bicycle_by_id(db, bicycle_id=bicycle_id, user_id=current_user.id)
