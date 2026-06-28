from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BicycleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

    model_config = {
        "json_schema_extra": {
            "examples": [{"name": "Mountain Bike"}]
        }
    }

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("Bicycle name is required")
        normalized = value.strip()
        if not normalized:
            raise ValueError("Bicycle name is required")
        return normalized


class PartResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    quantity: int
    stage: str


class BicycleResponse(BaseModel):
    id: int
    name: str
    status: str
    created_at: datetime


class BicycleDetailResponse(BicycleResponse):
    parts: list[PartResponse]
