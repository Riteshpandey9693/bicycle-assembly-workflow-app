from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Part(Base):
    __tablename__ = "parts"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="ck_parts_quantity_positive"),
        CheckConstraint(
            "stage in ('Procurement', 'Assembly', 'Done')",
            name="ck_parts_stage_valid",
        ),
        UniqueConstraint("bicycle_id", "name", name="uq_parts_bicycle_name"),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    stage = Column(String, nullable=False, default="Procurement")
    bicycle_id = Column(Integer, ForeignKey("bicycles.id"), nullable=False)

    bicycle = relationship("Bicycle", back_populates="parts")
