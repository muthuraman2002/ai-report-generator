from fastapi import APIRouter, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.config import get_settings
from app.core.dependencies import get_db
from app.core.security import Principal, Role, require_roles
from app.schemas.reports import ReportGenerateRequest, ReportRunRequest
from app.services.reports.service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/generate")
async def generate_report(
    payload: ReportGenerateRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(require_roles(Role.admin, Role.analyst)),
):
    service = ReportService(db, request.app.state.model_gateway, get_settings())
    return await service.generate(principal.tenant_id, payload.prompt, payload.collection, payload.limit)


@router.post("/validate")
async def validate_report(
    payload: ReportRunRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(require_roles(Role.admin, Role.analyst)),
):
    service = ReportService(db, request.app.state.model_gateway, get_settings())
    return await service.validate(principal.tenant_id, payload.pipeline, payload.limit)


@router.post("/run")
async def run_report(
    payload: ReportRunRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(require_roles(Role.admin, Role.analyst)),
):
    service = ReportService(db, request.app.state.model_gateway, get_settings())
    return await service.run(principal.tenant_id, payload.collection, payload.pipeline, payload.limit)
