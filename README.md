# Inventra

**Smarter Inventory. Better Business.**

Inventra is a Windows desktop inventory management system built with Python, PySide6, and SQLite.
It includes a desktop application shell, a database-backed dashboard, and a responsive read-only
mobile PWA for local development. The mobile dashboard reads through a token-protected API; it
does not write or cache inventory data. Master-data and transaction modules that have not yet
been implemented remain clearly marked as placeholders.

## Project documentation

- [Project overview](docs/PROJECT_OVERVIEW.md)
- [Technical audit](docs/TECHNICAL_AUDIT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Feature requirements](docs/FEATURES.md)
- [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [Progress](docs/PROGRESS.md)
- [Development standards](docs/DEVELOPMENT_STANDARDS.md)
- [Database design](docs/DATABASE_DESIGN.md)
- [Mobile, offline, local development and hosting](docs/LOCAL_DEVELOPMENT_AND_MOBILE.md)

## Setup

Requires Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For development and tests, install the pinned development requirements:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

Initialize (or migrate) the application database:

```powershell
python -m inventra
```

This starts the PySide6 application shell. To use a temporary or isolated database location:

```powershell
$env:INVENTRA_DATA_DIR = "C:\Temp\Inventra"
python -m inventra
```

The database and log are stored under `%LOCALAPPDATA%\Inventra\`. The current foundation does not
create sample inventory data. Use `INVENTRA_DATA_DIR` to select an alternate data directory for
development or testing. No `.env` file is required.

## Local mobile dashboard development

The mobile PWA and local read-only API are separate development processes. Install the optional
web API dependencies with `python -m pip install -r requirements-web.txt`. The complete Windows
local development and same-network mobile setup, including HTTPS requirements, is in
[LOCAL_DEVELOPMENT_AND_MOBILE.md](docs/LOCAL_DEVELOPMENT_AND_MOBILE.md). The API binds only to
loopback by default; do not expose the development server as a production service.