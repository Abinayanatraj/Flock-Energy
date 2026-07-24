from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import json

from app.models import MeterDetail, MeterConsumptionResponse
from app.client import UrjaPortalClient

PORTAL_URL = "https://urja-ops.flockenergy.tech"
USERNAME = "operator@urja.local"
PASSWORD = "urja-ops-2026"

client = UrjaPortalClient(base_url=PORTAL_URL, username=USERNAME, password=PASSWORD)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize authentication
    try:
        await client.authenticate()
    except Exception as e:
        print(f"Warning: Initial login failed ({e}). Service will retry on demand.")
    yield
    # Shutdown
    await client.close()

app = FastAPI(
    title="Urja Meter Ops API Service",
    description="A clean, structured REST API wrapper over the legacy Urja Meter Ops web portal.",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "upstream_authenticated": client.is_authenticated}

@app.get("/api/v1/meters/{meter_id}", response_model=MeterDetail, tags=["Meters"])
async def get_meter_details(meter_id: str):
    """Fetch details for a specific smart meter by ID."""
    return await client.get_meter(meter_id)

@app.get("/api/v1/meters/{meter_id}/consumption", response_model=MeterConsumptionResponse, tags=["Meters"])
async def get_meter_consumption(meter_id: str):
    """Fetch recent energy consumption logs for a given smart meter."""
    return await client.get_consumption(meter_id)

@app.get("/openapi.json", include_in_schema=False)
async def get_openapi_spec():
    return JSONResponse(app.openapi())