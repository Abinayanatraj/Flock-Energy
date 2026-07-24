from pydantic import BaseModel, Field
from typing import List, Optional

class MeterSummary(BaseModel):
    meter_id: str = Field(..., description="Unique identifier for the smart meter")
    serial_number: str
    status: str = Field(..., description="Active, Inactive, Maintenance, etc.")
    location: Optional[str] = None

class MeterDetail(MeterSummary):
    installation_date: Optional[str] = None
    network_node_id: Optional[str] = Field(None, description="Parent network/substation ID")
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ConsumptionRecord(BaseModel):
    timestamp: str
    kwh_consumed: float
    peak_demand_kw: Optional[float] = None

class MeterConsumptionResponse(BaseModel):
    meter_id: str
    unit: str = "kWh"
    records: List[ConsumptionRecord]

class NetworkNode(BaseModel):
    node_id: str
    node_type: str  # Substation, Feeder, Transformer
    parent_id: Optional[str] = None
    meters_connected: List[str] = []