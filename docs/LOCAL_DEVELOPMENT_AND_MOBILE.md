# Mobile Dashboard, Offline Use, and Local Development

## Implemented scope

- The Windows desktop application continues to use its local SQLite database and can run without a network connection.
- A React/TypeScript PWA provides a responsive, read-only view of the existing dashboard.
- The PWA reads the dashboard through the local FastAPI development service. It cannot query SQLite directly.
- The API exposes only `GET /api/v1/dashboard` and `GET /health`; there are no mobile write operations.
- No products, movements, low-stock counts, or valuation figures are fabricated.
- There is no public or production hosting configuration in this phase.

## Offline behavior

| Client | Offline behavior |
|---|---|
| Desktop | Continues to use its local SQLite database. |
| Mobile PWA shell | HTML, JavaScript, CSS, and static icons are precached and may launch offline after installation/first load. |
| Mobile dashboard data | Not cached. A live connection to the API and the desktop host is required to fetch or refresh it. |
| Mobile writes/synchronization | Not implemented. No offline edits or sync queue exist. |

This keeps the desktop's offline-first behavior while avoiding stale or conflicting mobile inventory
data. The SQLite database must remain local to the desktop; do not share its file over a network.

## Local development on Windows

Use separate PowerShell terminals from the repository root.

### 1. Install the optional API and PWA dependencies

```powershell
python -m pip install -r requirements-web.txt
Set-Location web
npm.cmd ci
```

The existing desktop runtime dependencies are still installed with `requirements.txt`.

### 2. Start the local dashboard API

In the first terminal, from the repository root:

```powershell
$env:INVENTRA_API_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
$env:INVENTRA_API_HOST = "127.0.0.1"
$env:INVENTRA_API_ALLOWED_ORIGINS = "http://127.0.0.1:5173"
python -m inventra.api
```

Keep the generated token available for the PWA connection form. The API initializes and reads the
same database location as the desktop app. The API binds only to loopback unless explicitly
configured otherwise.

### 3. Start the PWA locally

In the second terminal:

```powershell
Set-Location web
$env:VITE_INVENTRA_API_URL = "http://127.0.0.1:8000/api/v1"
npm.cmd run dev
```

Open the printed Vite URL on the development computer. Enter the API token in the connection form.
The PWA keeps the token in session storage only and offers a disconnect action.

### 4. View it on a phone on the same local network

Mobile access requires the computer and phone to share a trusted private network. Use a
development certificate trusted by both the computer and the phone; the API refuses non-loopback
binding without TLS. For example, with `mkcert` installed:

```powershell
mkcert -install
mkcert -cert-file dev-cert.pem -key-file dev-key.pem 192.168.1.23 localhost 127.0.0.1
```

Replace `192.168.1.23` with the computer's private LAN address. Install/trust the generated
development CA certificate on the phone using the phone's certificate-management instructions.
Do not copy the CA private key to the phone.

In the API terminal, set:

```powershell
$env:INVENTRA_API_HOST = "0.0.0.0"
$env:INVENTRA_API_TLS_CERTFILE = "C:\path\to\dev-cert.pem"
$env:INVENTRA_API_TLS_KEYFILE = "C:\path\to\dev-key.pem"
$env:INVENTRA_API_ALLOWED_ORIGINS = "https://192.168.1.23:4173"
python -m inventra.api
```

In the PWA terminal, build and preview over HTTPS:

```powershell
Set-Location web
$env:VITE_DEV_SERVER_HOST = "0.0.0.0"
$env:INVENTRA_WEB_TLS_CERTFILE = "C:\path\to\dev-cert.pem"
$env:INVENTRA_WEB_TLS_KEYFILE = "C:\path\to\dev-key.pem"
$env:VITE_INVENTRA_API_URL = "https://192.168.1.23:8000/api/v1"
npm.cmd run build
npm.cmd run preview
```

On the phone, open `https://192.168.1.23:4173`, trust the development certificate, and enter
the API token. The production build includes the PWA service worker; after its first successful
load, the static app shell can be opened offline, but dashboard data remains unavailable offline.
Allow the ports only on the private network in Windows Firewall. Do not configure router
port-forwarding or expose this development API to the public internet.

## Development and hosting boundary

Current hosting is local development and same-network preview only. The development token protects
the read-only API but is not account-based authentication or role authorization. This setup is not
suitable for business production data or public hosting.

Before production hosting, Inventra needs a central API and database, account/role management,
authorization, secure credential lifecycle, audit actor attribution, backups, monitoring, deployment
configuration, and a migration plan from local SQLite. The future web/mobile client must use that
central API; desktop SQLite files must never be shared across devices.
