import { useCallback, useEffect, useState } from "react";

type Movement = {
  product_name: string;
  sku: string;
  movement_type: string;
  quantity_delta_milliunits: number;
  occurred_at: string;
  reason: string;
};

type Dashboard = {
  total_products: number;
  units_in_stock_milliunits: number;
  low_stock_items: number | null;
  inventory_value_minor_units: number | null;
  inventory_currency_code: string | null;
  recent_movements: Movement[];
  active_category_count: number;
  products_with_stock_count: number;
};

const tokenStorageKey = "inventra-dev-api-token";
const apiBaseUrl = (
  import.meta.env.VITE_INVENTRA_API_URL ?? "http://127.0.0.1:8000/api/v1"
).replace(/\/+$/, "");

function quantity(milliunits: number): string {
  return (milliunits / 1000).toLocaleString(undefined, {
    maximumFractionDigits: 3,
  });
}

function movementTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.valueOf())
    ? value
    : date.toLocaleString(undefined, {
        dateStyle: "medium",
        timeStyle: "short",
      });
}

export default function App() {
  const [token, setToken] = useState(
    () => window.sessionStorage.getItem(tokenStorageKey) ?? "",
  );
  const [tokenInput, setTokenInput] = useState("");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);

  const loadDashboard = useCallback(async (apiToken: string) => {
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`${apiBaseUrl}/dashboard`, {
        headers: { Authorization: `Bearer ${apiToken}` },
        cache: "no-store",
      });
      if (response.status === 401) {
        throw new Error("The API token was rejected. Check it and reconnect.");
      }
      if (!response.ok) {
        throw new Error(`The Inventra API returned an error (${response.status}).`);
      }
      setDashboard((await response.json()) as Dashboard);
    } catch (reason) {
      setDashboard(null);
      setError(
        reason instanceof TypeError
          ? "Cannot reach the Inventra API. Check the connection and API address."
          : reason instanceof Error
            ? reason.message
            : "Could not load dashboard data.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const updateOnlineState = () => setIsOnline(navigator.onLine);
    window.addEventListener("online", updateOnlineState);
    window.addEventListener("offline", updateOnlineState);
    return () => {
      window.removeEventListener("online", updateOnlineState);
      window.removeEventListener("offline", updateOnlineState);
    };
  }, []);

  useEffect(() => {
    if (token) {
      void loadDashboard(token);
    }
  }, [loadDashboard, token]);

  function connect(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const nextToken = tokenInput.trim();
    if (!nextToken) {
      setError("Enter the development API token to connect.");
      return;
    }
    window.sessionStorage.setItem(tokenStorageKey, nextToken);
    setTokenInput("");
    setToken(nextToken);
  }

  function disconnect() {
    window.sessionStorage.removeItem(tokenStorageKey);
    setToken("");
    setDashboard(null);
    setError("");
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <a className="brand" href="/" aria-label="Inventra dashboard">
          <img src="/favicon.svg" alt="" width="42" height="42" />
          <span>
            <strong>Inventra</strong>
            <small>Smarter Inventory. Better Business.</small>
          </span>
        </a>
        <div
          className={`connection-pill ${isOnline && dashboard ? "connected" : ""}`}
          role="status"
          aria-live="polite"
        >
          <span className="status-dot" />
          {dashboard && isOnline ? "Connected" : isOnline ? "Not connected" : "Offline"}
        </div>
      </header>

      <section className="page-heading">
        <div>
          <p className="eyebrow">MOBILE DASHBOARD</p>
          <h1>Inventory at a glance</h1>
          <p className="muted">
            Read-only view of your desktop Inventra database.
          </p>
        </div>
        {token && (
          <div className="heading-actions">
            <button
              className="button secondary"
              type="button"
              onClick={() => void loadDashboard(token)}
              disabled={loading}
            >
              {loading ? "Refreshing…" : "Refresh"}
            </button>
            <button className="button text-button" type="button" onClick={disconnect}>
              Disconnect
            </button>
          </div>
        )}
      </section>

      {!token && (
        <section className="connect-card" aria-labelledby="connect-title">
          <div>
            <h2 id="connect-title">Connect to your desktop</h2>
            <p className="muted">
              Start the local Inventra API on your computer, then enter its
              development token. The token stays in this browser session.
            </p>
          </div>
          <form className="connect-form" onSubmit={connect}>
            <label htmlFor="api-token">Development API token</label>
            <input
              id="api-token"
              type="password"
              autoComplete="off"
              value={tokenInput}
              onChange={(event) => setTokenInput(event.target.value)}
              placeholder="Paste token"
              required
            />
            <button className="button primary" type="submit">
              Connect
            </button>
          </form>
        </section>
      )}

      {error && (
        <div className="notice error-notice" role="alert">
          <strong>Dashboard unavailable</strong>
          <span>{error}</span>
          <small>
            Mobile viewing needs the desktop API and an active network connection.
          </small>
        </div>
      )}

      {loading && !dashboard && <div className="loading-state">Loading dashboard…</div>}

      {dashboard && (
        <>
          <section className="metric-grid" aria-label="Inventory metrics">
            <MetricCard
              label="Total products"
              value={dashboard.total_products.toLocaleString()}
              detail="Active catalog records"
            />
            <MetricCard
              label="Units in stock"
              value={quantity(dashboard.units_in_stock_milliunits)}
              detail="From recorded stock movements"
            />
            <MetricCard
              label="Active categories"
              value={dashboard.active_category_count.toLocaleString()}
              detail={`${dashboard.products_with_stock_count.toLocaleString()} products with stock`}
            />
            <MetricCard
              label="Low stock"
              value={
                dashboard.low_stock_items === null
                  ? "Unavailable"
                  : dashboard.low_stock_items.toLocaleString()
              }
              detail="Reorder thresholds are not implemented"
            />
          </section>

          <section className="content-grid">
            <article className="panel movements-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">ACTIVITY</p>
                  <h2>Recent stock movements</h2>
                </div>
                <span className="record-count">
                  {dashboard.recent_movements.length} recent
                </span>
              </div>
              {dashboard.recent_movements.length === 0 ? (
                <div className="empty-state">
                  <strong>No stock movements yet</strong>
                  <span>
                    Movement records will appear here when available in the
                    connected database.
                  </span>
                </div>
              ) : (
                <div className="movement-list">
                  {dashboard.recent_movements.map((movement, index) => (
                    <article
                      className="movement-row"
                      key={`${movement.sku}-${movement.occurred_at}-${index}`}
                    >
                      <div className="movement-icon" aria-hidden="true">
                        {movement.movement_type === "receipt" ? "↓" : "↗"}
                      </div>
                      <div className="movement-description">
                        <strong>{movement.product_name}</strong>
                        <span>
                          {movement.sku} · {movement.movement_type}
                        </span>
                        <small>{movementTime(movement.occurred_at)}</small>
                      </div>
                      <div className="movement-quantity">
                        {quantity(movement.quantity_delta_milliunits)}
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </article>

            <aside className="panel summary-panel">
              <p className="eyebrow">SUMMARY</p>
              <h2>Inventory value</h2>
              <p className="summary-unavailable">
                {dashboard.inventory_value_minor_units === null ||
                dashboard.inventory_currency_code === null
                  ? "Unavailable"
                  : `${dashboard.inventory_currency_code} ${dashboard.inventory_value_minor_units}`}
              </p>
              <p className="muted">
                Valuation is not available until a costing policy is implemented.
              </p>
              <div className="view-only-label">
                <span aria-hidden="true">●</span> View-only mobile access
              </div>
            </aside>
          </section>
        </>
      )}

      <footer className="app-footer">
        <span>Connected to a local desktop database</span>
        <span>Mobile changes and offline sync are not supported</span>
      </footer>
    </main>
  );
}

function MetricCard({
  label,
  value,
  detail,
}: {
  label: string;
  value: string;
  detail: string;
}) {
  return (
    <article className="metric-card">
      <p>{label}</p>
      <strong>{value}</strong>
      <span>{detail}</span>
    </article>
  );
}
