from __future__ import annotations

import ipaddress
import os
from pathlib import Path

import uvicorn

from inventra.app.bootstrap import bootstrap
from inventra.application.services.dashboard_service import DashboardService
from inventra.config.settings import Settings
from inventra.infrastructure.repositories.sqlite_dashboard_repository import (
    SqliteDashboardRepository,
)
from inventra.api.app import create_app


def _is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def main() -> None:
    host = os.environ.get("INVENTRA_API_HOST", "127.0.0.1")
    try:
        port = int(os.environ.get("INVENTRA_API_PORT", "8000"))
    except ValueError as error:
        raise SystemExit("INVENTRA_API_PORT must be an integer.") from error
    if not 1 <= port <= 65535:
        raise SystemExit("INVENTRA_API_PORT must be between 1 and 65535.")

    api_token = os.environ.get("INVENTRA_API_TOKEN", "")
    if len(api_token) < 32:
        raise SystemExit(
            "Set INVENTRA_API_TOKEN to a random value of at least 32 characters. "
            "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )

    cert_path = os.environ.get("INVENTRA_API_TLS_CERTFILE")
    key_path = os.environ.get("INVENTRA_API_TLS_KEYFILE")
    if bool(cert_path) != bool(key_path):
        raise SystemExit(
            "Set both INVENTRA_API_TLS_CERTFILE and INVENTRA_API_TLS_KEYFILE."
        )
    if not _is_loopback(host) and not cert_path:
        raise SystemExit(
            "Non-loopback API binding requires TLS certificate and key files."
        )

    origins = tuple(
        origin.strip()
        for origin in os.environ.get("INVENTRA_API_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    )
    if not _is_loopback(host) and not origins:
        raise SystemExit(
            "Set INVENTRA_API_ALLOWED_ORIGINS to the exact HTTPS PWA origin "
            "before binding the API to a network interface."
        )

    database = bootstrap(Settings.from_environment())
    app = create_app(
        DashboardService(SqliteDashboardRepository(database)),
        api_token=api_token,
        cors_origins=origins,
    )
    uvicorn.run(
        app,
        host=host,
        port=port,
        ssl_certfile=Path(cert_path) if cert_path else None,
        ssl_keyfile=Path(key_path) if key_path else None,
    )


if __name__ == "__main__":
    main()
