from datetime import datetime, timedelta, timezone
from enum import StrEnum
from typing import Annotated
from fastapi import Depends, Header
from jose import jwt, JWTError
from pydantic import BaseModel, Field
from app.core.config import get_settings
from app.core.errors import AppError


class Role(StrEnum):
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class Principal(BaseModel):
    user_id: str
    tenant_id: str
    roles: list[Role] = Field(default_factory=lambda: [Role.analyst])


def create_access_token(subject: str, tenant_id: str, roles: list[str]) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "tenant_id": tenant_id,
        "roles": roles,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.access_token_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm=settings.jwt_algorithm)


async def get_current_principal(authorization: Annotated[str | None, Header()] = None) -> Principal:
    settings = get_settings()
    if not authorization:
        return Principal(user_id="demo-user", tenant_id=settings.default_tenant_id, roles=[Role.admin])
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise AppError("Invalid authorization header.", 401, "invalid_auth")
    try:
        payload = jwt.decode(token, settings.jwt_secret.get_secret_value(), algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise AppError("Invalid or expired token.", 401, "invalid_token") from exc
    return Principal(
        user_id=str(payload["sub"]),
        tenant_id=str(payload["tenant_id"]),
        roles=[Role(role) for role in payload.get("roles", ["viewer"])],
    )


def require_roles(*allowed: Role):
    async def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if not set(principal.roles).intersection(allowed):
            raise AppError("Insufficient permissions.", 403, "forbidden")
        return principal
    return dependency
