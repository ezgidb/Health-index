from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.health.parameters import specs_for
from app.health.scoring import compute_health_index
from app.models import Equipment, Measurement
from app.schemas import (
    EquipmentCreate,
    EquipmentRead,
    HealthIndexRead,
    MeasurementCreate,
    MeasurementRead,
    ParameterScore,
)

router = APIRouter(prefix="/equipment", tags=["equipment"])


def _get_equipment(session: Session, equipment_id: int) -> Equipment:
    equipment = session.get(Equipment, equipment_id)
    if equipment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ekipman bulunamadı")
    return equipment


@router.post("", response_model=EquipmentRead, status_code=status.HTTP_201_CREATED)
def create_equipment(payload: EquipmentCreate, session: Session = Depends(get_session)):
    equipment = Equipment(**payload.model_dump())
    session.add(equipment)
    session.commit()
    return equipment


@router.get("", response_model=list[EquipmentRead])
def list_equipment(session: Session = Depends(get_session)):
    return session.scalars(select(Equipment).order_by(Equipment.id)).all()


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(equipment_id: int, session: Session = Depends(get_session)):
    return _get_equipment(session, equipment_id)


@router.post(
    "/{equipment_id}/measurements",
    response_model=MeasurementRead,
    status_code=status.HTTP_201_CREATED,
)
def add_measurement(
    equipment_id: int, payload: MeasurementCreate, session: Session = Depends(get_session)
):
    equipment = _get_equipment(session, equipment_id)
    allowed = specs_for(equipment.type)
    if payload.parameter not in allowed:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"'{payload.parameter}' bu ekipman tipi için tanımlı değil. "
            f"Geçerli parametreler: {', '.join(allowed)}",
        )
    data = payload.model_dump(exclude_none=True)
    measurement = Measurement(equipment_id=equipment.id, **data)
    session.add(measurement)
    session.commit()
    return measurement


@router.get("/{equipment_id}/measurements", response_model=list[MeasurementRead])
def list_measurements(equipment_id: int, session: Session = Depends(get_session)):
    _get_equipment(session, equipment_id)
    return session.scalars(
        select(Measurement)
        .where(Measurement.equipment_id == equipment_id)
        .order_by(Measurement.measured_at)
    ).all()


@router.get("/{equipment_id}/health", response_model=HealthIndexRead)
def get_health(equipment_id: int, session: Session = Depends(get_session)):
    equipment = _get_equipment(session, equipment_id)
    rows = session.scalars(
        select(Measurement)
        .where(Measurement.equipment_id == equipment_id)
        .order_by(Measurement.measured_at, Measurement.id)
    ).all()
    latest = {m.parameter: m.value for m in rows}  # sonraki ölçüm öncekini ezer
    result = compute_health_index(equipment.type, latest)
    return HealthIndexRead(
        equipment_id=equipment.id,
        health_index=result.health_index,
        category=result.category,
        parameters=[ParameterScore(**vars(p)) for p in result.parameters],
        missing_parameters=result.missing_parameters,
    )
