"""Ekipman tipine göre izlenen izolasyon parametreleri.

UYARI (VARSAYIM): Aşağıdaki eşik ve ağırlıklar ilk sürüm için seçilmiş
yaklaşık değerlerdir. IEEE C57.104 / IEC 60599 (DGA), IEEE 43 (yalıtım
direnci, PI), IEC 60270 (kısmi deşarj) gibi standartlar ve üretici
verileriyle sahada doğrulanmalıdır.
"""

from dataclasses import dataclass

from app.models import EquipmentType


@dataclass(frozen=True)
class ParameterSpec:
    name: str
    unit: str
    good: float  # Bu değerde (veya daha iyisinde) puan 100
    bad: float  # Bu değerde (veya daha kötüsünde) puan 0
    weight: float

    @property
    def higher_is_better(self) -> bool:
        return self.good > self.bad


# Ortak izolasyon parametreleri (VARSAYIM)
_INSULATION_RESISTANCE = ParameterSpec("insulation_resistance", "MΩ", good=1000, bad=100, weight=3)
_POLARIZATION_INDEX = ParameterSpec("polarization_index", "-", good=4.0, bad=1.0, weight=3)
_TAN_DELTA = ParameterSpec("tan_delta", "%", good=0.5, bad=2.0, weight=3)
_PARTIAL_DISCHARGE = ParameterSpec("partial_discharge", "pC", good=10, bad=500, weight=4)

PARAMETERS: dict[EquipmentType, list[ParameterSpec]] = {
    EquipmentType.transformer: [
        _INSULATION_RESISTANCE,
        _POLARIZATION_INDEX,
        _TAN_DELTA,
        _PARTIAL_DISCHARGE,
        ParameterSpec("dga_tdcg", "ppm", good=720, bad=4630, weight=4),
        ParameterSpec("oil_moisture", "ppm", good=10, bad=35, weight=2),
        ParameterSpec("oil_breakdown_voltage", "kV", good=60, bad=30, weight=2),
        ParameterSpec("hot_spot_temperature", "°C", good=98, bad=140, weight=2),
    ],
    EquipmentType.generator: [
        _INSULATION_RESISTANCE,
        _POLARIZATION_INDEX,
        _TAN_DELTA,
        _PARTIAL_DISCHARGE,
        ParameterSpec("winding_temperature", "°C", good=105, bad=155, weight=2),
    ],
    EquipmentType.cable_joint: [
        _INSULATION_RESISTANCE,
        _TAN_DELTA,
        ParameterSpec("partial_discharge", "pC", good=5, bad=100, weight=4),
        ParameterSpec("thermal_delta_t", "°C", good=1, bad=15, weight=3),
    ],
}


def specs_for(equipment_type: EquipmentType) -> dict[str, ParameterSpec]:
    return {spec.name: spec for spec in PARAMETERS[equipment_type]}
