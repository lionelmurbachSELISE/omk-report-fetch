# OMK Operations Helper

Internal tooling for generating operational reports and data exports from the ORDERMONKEY and Subway backoffice systems. The application fetches order data via the respective GraphQL APIs using a session cookie provided at runtime, processes the data server-side, and returns formatted Excel workbooks or structured JSON for display in the browser.

No credentials are stored server-side. The session cookie is passed from the frontend per request and never persisted.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, uvicorn |
| Frontend | React 18, TypeScript, Vite |
| Excel generation | openpyxl |
| Auth (production) | SELISE Blocks IAM |
| Containerization | Docker, nginx |

---

## Features

### Reports and Exports

**Accounting Export (XLSX)**
General-purpose accounting export for multiple clients. Produces one Excel sheet per branch with order-level data including date, order number, totals, discounts, tax, tips, payment method and order type. Supported clients: Kitchen Reunion, LAAX, Pizza Nation, Vapiano, BSC Young Boys, Daddy Food, Crustopia, Burgermeister, Camping Bad Ragaz, Mit & Ohne, Manora, Babus Bakery.

**Burgermeister Export (XLSX)**
Dedicated export for all Burgermeister branches (currently 14 locations across Switzerland). Produces one sheet per branch, formatted with the Burgermeister brand colors.

**Camping Bad Ragaz Season Overview (XLSX)**
Multi-sheet season report covering the full OMK operation at Camping Bad Ragaz. Includes monthly overview, upselling analysis, top products, platform comparison (OMK Kiosk/App vs. Lightspeed traditional POS), and per-month product breakdowns. Lightspeed orders are tracked separately rather than excluded, enabling a side-by-side basket-size comparison.

**BSC Young Boys Season Dashboard (React)**
Interactive in-browser dashboard for the YB stadium operation. Displays season KPIs (total revenue, average match revenue, order count, best/worst match, kiosk vs. app split), a revenue bar chart across all matches, overall top products, and expandable per-match cards with channel split, peak hour, hourly timeline sparkline, box-level revenue breakdown, and match-level top products. Supports DE/EN language toggle. Zero-revenue matches are filtered from charts and worst-match KPI.

**BSC Young Boys Combo Dashboard (React)**
Supplementary dashboard for YB combo/bundle analysis. Tracks combo meal performance alongside individual product sales.

**Leopold, Saas Device Dashboard (React)**
In-browser dashboard for the Leopold/Saas operation analysing KIOSK vs. Handheld device split. Shows total orders, revenue, average and median basket size per device type, payment method breakdown, hourly order distribution, top products, and a daily revenue trend chart. Useful for evaluating staff-assisted Handheld ordering alongside self-service KIOSK usage.

**No-Junk Modifier Dashboard (React)**
Analysis dashboard tracking orders with and without junk modifiers, used to evaluate upsell and product modifier performance.

**Mit & Ohne KPI Report (XLSX)**
One-pager style multi-sheet KPI report for the Mit & Ohne operation. Covers revenue per location, product breakdown, Yaprak size breakdown (120g/150g/180g), basket size per location, upsell analysis and drink revenue.

**Vapiano Report**
Dedicated report view for the Vapiano location.

**Health Dashboard**
Internal status view showing API reachability and data freshness per configured organisation.

---

## Project Structure

```
report-fetch/
  backend/
    app/
      main.py               # FastAPI app, all API endpoints
      accounting_export.py  # All Excel report builders
      request_types.py      # GraphQL request definitions per backoffice
      models.py             # Pydantic request/response models
      tcpos_mapping.py      # TC-POS product mapping helpers
    .venv/                  # Python virtual environment (not committed)
  frontend/
    src/
      App.tsx                    # Main UI, templates, branch definitions
      YBSeasonDashboard.tsx      # YB season interactive dashboard
      YBComboDashboard.tsx       # YB combo/bundle analysis dashboard
      LeopoldDashboard.tsx       # Leopold/Saas KIOSK vs Handheld dashboard
      NoJunkModifierDashboard.tsx # No-junk modifier analysis dashboard
      VapianoReport.tsx          # Vapiano report component
      HealthDashboard.tsx        # Health status component
      utils/api.ts               # API base URL helper
      auth/                      # Blocks IAM auth (bypassed in dev mode)
    .env                    # Local env vars (gitignored, see below)
  .github/
    workflows/              # CI/CD via GitHub Actions
    variables/vars.env      # Non-secret deploy config
  Dockerfile                # Production container (nginx + static build)
  nginx.conf                # nginx config for the container
```

---

## Local Development

### Prerequisites

- Python 3.12
- Node.js 18 or later
- npm

### Backend

The backend requires a virtual environment. If `.venv` does not exist yet:

```bash
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Start the dev server with hot reload:

```bash
C:\_Dev\omk-report-fetch\report-fetch\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

The API is then available at `http://127.0.0.1:8001`. The OpenAPI docs are at `http://127.0.0.1:8001/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dev server starts at `http://localhost:5173` and proxies `/api` requests to the backend at `http://127.0.0.1:8001`.

No `.env` file is required for local development. In dev mode, the SELISE Blocks authentication is bypassed automatically (`import.meta.env.DEV`). The backend URL defaults to `http://127.0.0.1:8000` if `VITE_API_BASE` is not set.

### Environment Variables (production only)

Create `frontend/.env` for production builds:

```
VITE_BLOCKS_API_URL=https://api.seliseblocks.com
VITE_X_BLOCKS_KEY=<blocks-tenant-key>
VITE_PROJECT_SLUG=<blocks-project-slug>
VITE_API_BASE=<backend-url>
```

This file is gitignored and must never be committed.

---

## How it Works

1. The user selects a template (client + date range) in the browser.
2. The frontend sends a POST request to the relevant `/api/*` endpoint with the session cookie from the backoffice (pasted manually by the user), the organisation ID, branch UUIDs, and date range.
3. The FastAPI backend issues paginated GraphQL requests to the backoffice API, aggregates the results, and builds an Excel workbook or JSON response.
4. For Excel endpoints the browser receives the file as an attachment and triggers a download. For dashboard endpoints the JSON is rendered directly in the browser.

The session cookie is the user's own active backoffice session. It is used once per request and is not stored anywhere on the server.

---

## Adding a New Client Template

**Backend (`backend/app/accounting_export.py`):**

```python
MY_CLIENT_BRANCHES = {
    "branch-uuid-no-dashes": "Branch Name",
}
# Add to BRANCH_LABELS spread:
BRANCH_LABELS = {..., **MY_CLIENT_BRANCHES}
# Add to ORG_LABELS:
ORG_LABELS = {..., "org-uuid-with-dashes": "Client Name"}
```

**Frontend (`frontend/src/App.tsx`):**

```typescript
const MY_CLIENT_BRANCHES = [
  { id: "branch-uuid", name: "Branch Name" },
] as const;

// Add to BRANCH_NAME_BY_ID spread
// Add to TEMPLATES array:
{
  id: "my_client",
  name: "Client Name",
  backofficeId: "ordermonkey" as BackofficeId,
  orgId: "org-uuid-with-dashes",
  branches: MY_CLIENT_BRANCHES.map((b) => normalizeBranchId(b.id)),
},
```

---

## Production Deployment

The application is deployed as a Docker container via GitHub Actions to SELISE Blocks Cloud (Azure AKS). The frontend is built as a static bundle served by nginx; the backend runs as a separate service.

Deployment is triggered by pushing to the `prod` branch. See `.github/workflows/` for the pipeline definition.

---

## Security Notes

- Session cookies are passed as request body parameters and are never logged or stored.
- The `.gitignore` excludes `.env`, `orgs.json`, `health_results.json`, `*.log`, and any debug scripts that may contain credentials.
- Branch UUIDs and organisation IDs are hardcoded in the source. These are internal identifiers and are not credentials, but the repository should remain private to avoid exposing the client list.
