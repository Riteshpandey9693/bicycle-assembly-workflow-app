from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.part import PartMutationResponse, QuantityUpdateRequest
from app.services.part_service import progress_part_to_next_stage, update_part_quantity

router = APIRouter(prefix="/parts", tags=["Parts"])


@router.put(
    "/{part_id}/quantity",
    response_model=PartMutationResponse,
    summary="Update part quantity",
    description="Updates the quantity of a part. Quantity must be greater than zero.",
    responses={
        400: {"description": "Invalid quantity or stage"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
        404: {"description": "Part not found"},
    },
)
def update_quantity(
    part_id: int,
    payload: QuantityUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return update_part_quantity(
        db,
        part_id=part_id,
        quantity=payload.quantity,
        user_id=current_user.id,
    )


@router.put(
    "/{part_id}/next-stage",
    response_model=PartMutationResponse,
    summary="Progress part to next stage",
    description=(
        "Moves a part through the workflow: Procurement → Assembly → Done. "
        "Bicycle status becomes Done when all parts reach Done."
    ),
    responses={
        400: {"description": "Part already completed or invalid stage"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
        404: {"description": "Part not found"},
    },
)
def next_stage(
    part_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return progress_part_to_next_stage(db, part_id=part_id, user_id=current_user.id)
