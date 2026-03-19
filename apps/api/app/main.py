from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes.refresh_routes import router as refresh_router
from .routes.auth_routes import router as auth_router
from .routes.reef_routes import router as reef_router
from .routes.dashboard_routes import router as dashboard_router
from .routes.station_routes import router as station_router
from .core.scheduler import start_scheduler, stop_scheduler
from .services.noaa_refresh_service import refresh_all_stations_cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    # run one refresh immediately on startup
    try:
        refresh_all_stations_cache()
    except Exception as e:
        print(f"Initial NOAA refresh failed: {e}")

    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="Coral Reef Intelligence API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(reef_router, prefix="/reef", tags=["reef"])
app.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
app.include_router(station_router, prefix="/stations", tags=["stations"])
app.include_router(refresh_router, prefix="/refresh", tags=["refresh"])

@app.get("/")
def root():
    return {"message": "Coral Reef Intelligence Platform API"}


@app.get("/health")
def health():
    return {"status": "ok"}