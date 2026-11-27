from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models import EquipmentType


class EquipmentCreate(BaseModel):
    name: str
    type: EquipmentType
    location: str | None = None
    installed_on: date | None = None


class EquipmentRead(EquipmentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class MeasurementCreate(BaseModel):
    parameter: str
    value: float
    measured_at: datetime | None = None


class MeasurementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    equipment_id: int
    parameter: str
    value: float
    measured_at: datetime


class ParameterScore(BaseModel):
    parameter: str
    value: float
    unit: str
    score: float
    weight: float


class HealthIndexRead(BaseModel):
    equipment_id: int
    health_index: float | None
    category: str | None
    parameters: list[ParameterScore]
    missing_parameters: list[str]
