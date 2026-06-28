from pydantic import BaseModel


class LoginRequest(BaseModel):
    email: str
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [{"email": "admin@example.com", "password": "password123"}]
        }
    }


class LoginResponse(BaseModel):
    success: bool
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
