from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BicycleForbiddenError, BicycleNotFoundError
from app.core.logger import logger
from app.models.bicycle import Bicycle
from app.models.part import Part

DEFAULT_PART_NAMES = ("Body", "Wheel", "Handle")
STAGE_PROCUREMENT = "Procurement"
STAGE_DONE = "Done"
BICYCLE_STATUS_IN_PROGRESS = "In Progress"
BICYCLE_STATUS_DONE = "Done"


def calculate_bicycle_status(parts: list[Part]) -> str:
    if parts and all(part.stage == STAGE_DONE for part in parts):
        return BICYCLE_STATUS_DONE
    return BICYCLE_STATUS_IN_PROGRESS


def create_bicycle(session: Session, *, name: str, user_id: int) -> dict:
    try:
        bicycle = Bicycle(name=name, user_id=user_id)
        session.add(bicycle)
        session.flush()

        for part_name in DEFAULT_PART_NAMES:
            session.add(
                Part(
                    bicycle_id=bicycle.id,
                    name=part_name,
                    quantity=1,
                    stage=STAGE_PROCUREMENT,
                )
            )

        session.commit()
        logger.info("Bicycle created: id=%s name=%s user_id=%s", bicycle.id, name, user_id)
    except Exception:
        session.rollback()
        raise

    return get_bicycle_by_id(session, bicycle_id=bicycle.id, user_id=user_id)


def get_bicycles(session: Session, *, user_id: int) -> list[dict]:
    bicycles = (
        session.query(Bicycle)
        .options(selectinload(Bicycle.parts))
        .filter(Bicycle.user_id == user_id)
        .order_by(Bicycle.created_at.desc(), Bicycle.id.desc())
        .all()
    )
    return [_serialize_bicycle(bicycle) for bicycle in bicycles]


def get_bicycle_by_id(session: Session, *, bicycle_id: int, user_id: int) -> dict:
    bicycle = (
        session.query(Bicycle)
        .options(selectinload(Bicycle.parts))
        .filter(Bicycle.id == bicycle_id)
        .first()
    )
    if bicycle is None:
        raise BicycleNotFoundError
    if bicycle.user_id != user_id:
        raise BicycleForbiddenError
    return _serialize_bicycle(bicycle, include_parts=True)


def _serialize_bicycle(bicycle: Bicycle, *, include_parts: bool = False) -> dict:
    data = {
        "id": bicycle.id,
        "name": bicycle.name,
        "status": calculate_bicycle_status(list(bicycle.parts)),
        "created_at": bicycle.created_at,
    }
    if include_parts:
        data["parts"] = [
            {
                "id": part.id,
                "name": part.name,
                "quantity": part.quantity,
                "stage": part.stage,
            }
            for part in bicycle.parts
        ]
    return data
