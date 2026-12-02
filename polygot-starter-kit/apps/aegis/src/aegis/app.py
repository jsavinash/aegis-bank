"""FastAPI application factory for the Aegis AI plane."""

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .ai import router as ai_router
from .api import aml, cases, core, fraud, investigation, kyc, models, ops, supervisor
from .security import require_principal
from .settings import settings


def _error(status_code: int, message: str, details: object = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": status_code, "message": message, "details": details}},
    )


def create_app() -> FastAPI:
    app = FastAPI(
        title="Aegis AI Plane",
        version="0.1.0",
        dependencies=[Depends(require_principal)],
    )
    app.include_router(fraud.router)
    app.include_router(aml.router)
    app.include_router(cases.router)
    app.include_router(kyc.router)
    app.include_router(investigation.router)
    app.include_router(core.router)
    app.include_router(models.router)
    app.include_router(supervisor.router)
    app.include_router(ops.router)
    app.include_router(ai_router.router)

    @app.exception_handler(HTTPException)
    async def _http_handler(request: Request, exc: HTTPException) -> JSONResponse:
        return _error(exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return _error(422, "validation error", exc.errors())

    @app.get("/health")
    def health() -> dict:
        return {"ok": True, "level": settings.log_level}

    return app


app = create_app()
