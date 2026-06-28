from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import (
    InvalidQuantityError,
    InvalidStageError,
    PartAlreadyCompletedError,
    PartForbiddenError,
    PartNotFoundError,
)
from app.core.logger import logger
from app.models.bicycle import Bicycle
from app.models.part import Part
from app.services.bicycle_service import calculate_bicycle_status

STAGE_PROCUREMENT = "Procurement"
STAGE_ASSEMBLY = "Assembly"
STAGE_DONE = "Done"
VALID_STAGES = (STAGE_PROCUREMENT, STAGE_ASSEMBLY, STAGE_DONE)


def get_next_stage(stage: str) -> str | None:
    if stage == STAGE_PROCUREMENT:
        return STAGE_ASSEMBLY
    if stage == STAGE_ASSEMBLY:
        return STAGE_DONE
    if stage == STAGE_DONE:
        return None
    raise InvalidStageError


def update_part_quantity(session: Session, *, part_id: int, quantity: int, user_id: int) -> dict:
    if quantity < 1:
        raise InvalidQuantityError

    part = _get_part_for_user(session, part_id=part_id, user_id=user_id)
    part.quantity = quantity
    session.commit()
    session.refresh(part)

    logger.info(
        "Part quantity updated: part_id=%s quantity=%s user_id=%s",
        part_id,
        quantity,
        user_id,
    )

    return _serialize_mutation(
        part,
        message="Quantity updated successfully",
    )


def progress_part_to_next_stage(session: Session, *, part_id: int, user_id: int) -> dict:
    part = _get_part_for_user(session, part_id=part_id, user_id=user_id)
    next_stage = get_next_stage(part.stage)
    if next_stage is None:
        raise PartAlreadyCompletedError

    part.stage = next_stage
    session.commit()
    session.refresh(part)

    logger.info(
        "Part progressed: part_id=%s stage=%s user_id=%s",
        part_id,
        next_stage,
        user_id,
    )

    return _serialize_mutation(
        part,
        message="Part moved to next stage successfully",
    )


def _get_part_for_user(session: Session, *, part_id: int, user_id: int) -> Part:
    part = (
        session.query(Part)
        .options(joinedload(Part.bicycle).joinedload(Bicycle.parts))
        .filter(Part.id == part_id)
        .first()
    )
    if part is None:
        raise PartNotFoundError
    if part.bicycle is None or part.bicycle.user_id != user_id:
        raise PartForbiddenError
    if part.stage not in VALID_STAGES:
        raise InvalidStageError
    return part


def _serialize_mutation(part: Part, *, message: str) -> dict:
    return {
        "success": True,
        "message": message,
        "part": {
            "id": part.id,
            "part_name": part.name,
            "quantity": part.quantity,
            "stage": part.stage,
        },
        "bicycle_status": calculate_bicycle_status(list(part.bicycle.parts)),
    }
