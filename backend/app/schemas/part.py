from pydantic import BaseModel, Field


class QuantityUpdateRequest(BaseModel):
    quantity: int = Field(..., gt=0)


class PartDetailResponse(BaseModel):
    id: int
    part_name: str
    quantity: int
    stage: str


class PartMutationResponse(BaseModel):
    success: bool
    message: str
    part: PartDetailResponse
    bicycle_status: str
