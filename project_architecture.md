# AI Ocean Data Site — How It All Works

## High-Level Architecture

```mermaid
graph LR
    subgraph Data Layer
        A[("SQLite / PostgreSQL<br/>ocean_metrics table")]
    end

    subgraph Backend
        B["FastAPI Server<br/>:8000"]
    end

    subgraph Frontend
        C["Streamlit Dashboard<br/>:8501"]
    end

    subgraph Data Pipeline
        D["seed_db.py<br/>(or NOAA/Allen APIs)"]
    end

    D -- "writes rows" --> A
    A -- "SQLAlchemy ORM" --> B
    B -- "REST API (JSON)" --> C
    C -- "renders charts<br/>& maps" --> E["User's Browser"]
```

---

## Component Breakdown

### 1. Database Layer — [backend/database.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/database.py) + [backend/models.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/models.py)

| File | Purpose |
|------|---------|
| [models.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/models.py) | Defines the [OceanMetrics](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/models.py#6-19) table schema (SST, pH, DHW, health_score, anomaly, forecasts) |
| [database.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/database.py) | Creates the SQLAlchemy engine. Tries PostgreSQL first; **falls back to SQLite** if unavailable |

**How it connects:** Every API endpoint uses [get_db()](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/database.py#53-63) as a FastAPI dependency to get a database session.

---

### 2. Backend API — [backend/main.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/main.py)

[main.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/main.py) is a **FastAPI** app that exposes REST endpoints:

| Endpoint | What it returns |
|----------|----------------|
| `GET /` | Server status |
| `GET /health` | Health check (`{"status": "healthy"}`) |
| `GET /data/latest` | Most recent ocean reading (SST, pH, health, forecasts) |
| `GET /data/timeseries?days=N` | Last N days of readings with forecast fields |
| `GET /data/anomalies` | Records flagged as anomalies |
| `GET /stats` | Aggregate averages (avg SST, avg pH, avg health, anomaly count) |

**How it connects:** Each endpoint queries the [OceanMetrics](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/backend/models.py#6-19) table via SQLAlchemy and returns JSON. The Streamlit frontend calls these endpoints.

---

### 3. Frontend Dashboard — [frontend/app.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/frontend/app.py)

[app.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/frontend/app.py) is a **Streamlit** app with 6 tabs:

| Tab | Data Source (API) | Visualization |
|-----|-------------------|---------------|
| **Overview** | `/stats`, `/data/latest` | KPI metric cards + health trend line chart |
| **Live Trends** | `/data/timeseries` | SST, pH, health line charts + anomaly pie chart |
| **Predictions** | `/data/timeseries` | Actual vs Forecast charts for pH and SST |
| **Anomalies** | `/data/anomalies` | Anomaly data table + scatter timeline |
| **Map View** | `/data/timeseries` | Interactive map of reef locations |
| **Raw Data** | All endpoints | Raw JSON and dataframes |

**How it connects:** On every page load, the app calls `requests.get()` to the FastAPI backend at `http://localhost:8000`, then renders the JSON responses as Plotly charts and Streamlit widgets.

---

### 4. Data Pipeline — [seed_db.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/seed_db.py) + `pipeline/`

| Component | Purpose |
|-----------|---------|
| [seed_db.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/seed_db.py) | Seeds 30 days of demo data across 12 US reef locations |
| [pipeline/fetch_noaa.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/pipeline/fetch_noaa.py) | Downloads real NOAA NetCDF files (SST, DHW) |
| [pipeline/fetch_allen.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/pipeline/fetch_allen.py) | Fetches reef polygons from Allen Coral Atlas |
| [pipeline/clean_transform.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/pipeline/clean_transform.py) | Validates and cleans data |
| [pipeline/merge_data.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/pipeline/merge_data.py) | Spatial merge of ocean data with reef boundaries |
| [pipeline/run_pipeline.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/pipeline/run_pipeline.py) | Orchestrates the full pipeline |

> Currently the project uses [seed_db.py](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/seed_db.py) for demo data. In production, the pipeline would fetch real data from NOAA/Allen APIs daily.

---

## Request Flow (End to End)

```mermaid
sequenceDiagram
    participant User as User Browser
    participant ST as Streamlit :8501
    participant API as FastAPI :8000
    participant DB as SQLite DB

    User->>ST: Opens http://localhost:8501
    ST->>API: GET /health
    ST->>API: GET /stats
    ST->>API: GET /data/latest
    ST->>API: GET /data/timeseries?days=30
    ST->>API: GET /data/anomalies
    API->>DB: SQL queries via SQLAlchemy
    DB-->>API: Query results
    API-->>ST: JSON responses
    ST-->>User: Rendered Plotly charts & metrics
```

---

## Key Config Files

| File | Purpose |
|------|---------|
| [.env](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/.env) | Database URL, NOAA/Allen API URLs |
| [.streamlit/config.toml](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/.streamlit/config.toml) | Streamlit theme (colors, font) |
| [requirements.txt](file:///c:/Users/Meet%20Modi/Downloads/coralreefdashboard%20Manoj%20updated%20Version/requirements.txt) | Python dependencies |

## How to Run

```powershell
# 1. Seed the database
.\venv\Scripts\python.exe seed_db.py

# 2. Start the backend (Terminal 1)
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# 3. Start the dashboard (Terminal 2)
.\venv\Scripts\python.exe -m streamlit run frontend/app.py --server.port 8501
```
