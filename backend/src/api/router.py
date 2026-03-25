"""API router aggregating all v1 routes."""

from fastapi import APIRouter

from src.api.v1 import dbs, query

api_router = APIRouter()

api_router.include_router(dbs.router, prefix="/dbs", tags=["Databases"])
api_router.include_router(query.router, tags=["Queries"])
