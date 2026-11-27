import enum
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class EquipmentType(str, enum.Enum):
    transformer = "transformer"
    generator = "generator"
    cable_joint = "cable_joint"


class Equipment(Base):
    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    type: Mapped[EquipmentType] = mapped_column(Enum(EquipmentType))
    location: Mapped[str | None] = mapped_column(String(200), default=None)
    installed_on: Mapped[date | None] = mapped_column(Date, default=None)

    measurements: Mapped[list["Measurement"]] = relationship(
        back_populates="equipment", cascade="all, delete-orphan"
    )


class Measurement(Base):
    __tablename__ = "measurement"

    id: Mapped[int] = mapped_column(primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipment.id"), index=True)
    parameter: Mapped[str] = mapped_column(String(64))
    value: Mapped[float] = mapped_column(Float)
    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    equipment: Mapped[Equipment] = relationship(back_populates="measurements")
