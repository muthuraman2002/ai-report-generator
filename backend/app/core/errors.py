from fastapi import FastAPI, Request
from fastapi.responses import ORJSONResponse
from pydantic import BaseModel


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, code: str = "app_error") -> None:
        self.message = message
        self.status_code = status_code
        self.code = code


class ErrorResponse(BaseModel):
    code: str
    message: str
    request_id: str | None = None


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return ORJSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                code=exc.code,
                message=exc.message,
                request_id=getattr(request.state, "request_id", None),
            ).model_dump(),
        )
