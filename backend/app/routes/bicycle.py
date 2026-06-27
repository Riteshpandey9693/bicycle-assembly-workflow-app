from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.bicycle import BicycleCreate, BicycleDetailResponse, BicycleResponse
from app.services.bicycle_service import (
    BicycleForbiddenError,
    BicycleNotFoundError,
    create_bicycle,
    get_bicycle_by_id,
    get_bicycles,
)

router = APIRouter(prefix="/bicycles", tags=["bicycles"])


@router.post("", response_model=BicycleDetailResponse, status_code=status.HTTP_201_CREATED)
def create(
    payload: BicycleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return create_bicycle(db, name=payload.name, user_id=current_user.id)


@router.get("", response_model=list[BicycleResponse])
def list_bicycles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[dict]:
    return get_bicycles(db, user_id=current_user.id)


@router.get("/{bicycle_id}", response_model=BicycleDetailResponse)
def detail(
    bicycle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    try:
        return get_bicycle_by_id(db, bicycle_id=bicycle_id, user_id=current_user.id)
    except BicycleNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bicycle not found")
    except BicycleForbiddenError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
