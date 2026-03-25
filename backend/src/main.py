"""FastAPI application entry point."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.router import api_router
from src.config import config
from src.utils.exceptions import AppException

app = FastAPI(
    title="Database Query Tool API",
    description="RESTful API for database query tool supporting PostgreSQL connections, metadata extraction, SQL queries, and natural language to SQL conversion",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle application exceptions."""
    status_code = 400
    if exc.code == "DATABASE_NOT_FOUND":
        status_code = 404
    elif exc.code == "LLM_ERROR":
        status_code = 500

    return JSONResponse(
        status_code=status_code,
        content=exc.to_dict(),
    )


app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
