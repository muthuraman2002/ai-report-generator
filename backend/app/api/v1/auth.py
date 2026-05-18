from fastapi import APIRouter
from pydantic import BaseModel, EmailStr
from app.core.security import create_access_token
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/login")
async def login(payload: LoginRequest):
    settings = get_settings()
    token = create_access_token(payload.email, settings.default_tenant_id, ["admin"])
    return {"access_token": token, "token_type": "bearer"}
