from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.part import PartMutationResponse, QuantityUpdateRequest
from app.services.part_service import (
    InvalidQuantityError,
    InvalidStageError,
    PartAlreadyCompletedError,
    PartForbiddenError,
    PartNotFoundError,
    progress_part_to_next_stage,
    update_part_quantity,
)

router = APIRouter(prefix="/parts", tags=["parts"])


@router.put("/{part_id}/quantity", response_model=PartMutationResponse)
def update_quantity(
    part_id: int,
    payload: QuantityUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    try:
        return update_part_quantity(
            db,
            part_id=part_id,
            quantity=payload.quantity,
            user_id=current_user.id,
        )
    except InvalidQuantityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity must be greater than zero",
        )
    except PartNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Part not found")
    except PartForbiddenError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    except InvalidStageError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid part stage")


@router.put("/{part_id}/next-stage", response_model=PartMutationResponse)
def next_stage(
    part_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    try:
        return progress_part_to_next_stage(db, part_id=part_id, user_id=current_user.id)
    except PartAlreadyCompletedError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Part is already completed",
        )
    except PartNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Part not found")
    except PartForbiddenError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    except InvalidStageError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid part stage")
