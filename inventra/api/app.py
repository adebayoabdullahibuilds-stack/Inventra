from __future__ import annotations

import secrets
from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from inventra.application.services.dashboard_service import DashboardService


class MovementResponse(BaseModel):
    product_name: str
    sku: str
    movement_type: str
    quantity_delta_milliunits: int
    occurred_at: str
    reason: str


class DashboardResponse(BaseModel):
    total_products: int
    units_in_stock_milliunits: int
    low_stock_items: int | None
    inventory_value_minor_units: int | None
    inventory_currency_code: str | None
    recent_movements: list[MovementResponse]
    active_category_count: int
    products_with_stock_count: int


class HealthResponse(BaseModel):
    status: str


def create_app(
    dashboard_service: DashboardService,
    *,
    api_token: str,
    cors_origins: Sequence[str] = (),
) -> FastAPI:
    if len(api_token) < 32:
        raise ValueError("The development API token must be at least 32 characters.")
    if any(origin == "*" for origin in cors_origins):
        raise ValueError("Wildcard CORS origins are not allowed.")

    bearer = HTTPBearer(auto_error=False)
    app = FastAPI(
        title="Inventra local development API",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(cors_origins),
        allow_methods=["GET"],
        allow_headers=["Authorization"],
    )

    def authorize(
        credentials: Annotated[
            HTTPAuthorizationCredentials | None,
            Depends(bearer),
        ],
    ) -> None:
        if (
            credentials is None
            or credentials.scheme.lower() != "bearer"
            or not secrets.compare_digest(credentials.credentials, api_token)
        ):
            raise HTTPException(
                status_code=401,
                detail="Missing or invalid development API token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.get(
        "/api/v1/dashboard",
        response_model=DashboardResponse,
        dependencies=[Depends(authorize)],
    )
    def dashboard() -> DashboardResponse:
        return DashboardResponse(**dashboard_service.get_snapshot())

    return app
