"""Sağlık indeksi hesaplama.

Yöntem (VARSAYIM, ilk sürüm):
1. Her parametre, iyi ve kötü eşikleri arasında doğrusal olarak 0-100 puana çevrilir.
2. Sağlık indeksi, ölçülen parametrelerin ağırlıklı ortalamasıdır.
3. Ölçülmemiş parametreler hesaba katılmaz, `missing_parameters` içinde raporlanır.
"""

from dataclasses import dataclass

from app.health.parameters import ParameterSpec, specs_for
from app.models import EquipmentType

# Kategori alt sınırları (VARSAYIM)
CATEGORIES: list[tuple[float, str]] = [
    (80, "iyi"),
    (60, "orta"),
    (40, "zayif"),
    (0, "kritik"),
]


def score_parameter(spec: ParameterSpec, value: float) -> float:
    ratio = (value - spec.bad) / (spec.good - spec.bad)
    return round(max(0.0, min(1.0, ratio)) * 100, 1)


def categorize(health_index: float) -> str:
    for lower, label in CATEGORIES:
        if health_index >= lower:
            return label
    return CATEGORIES[-1][1]


@dataclass
class ScoredParameter:
    parameter: str
    value: float
    unit: str
    score: float
    weight: float


@dataclass
class HealthResult:
    health_index: float | None
    category: str | None
    parameters: list[ScoredParameter]
    missing_parameters: list[str]


def compute_health_index(equipment_type: EquipmentType, latest: dict[str, float]) -> HealthResult:
    """`latest`: parametre adı -> en son ölçülen değer."""
    specs = specs_for(equipment_type)
    scored = [
        ScoredParameter(name, latest[name], spec.unit, score_parameter(spec, latest[name]), spec.weight)
        for name, spec in specs.items()
        if name in latest
    ]
    missing = [name for name in specs if name not in latest]

    if not scored:
        return HealthResult(None, None, [], missing)

    total_weight = sum(p.weight for p in scored)
    hi = round(sum(p.score * p.weight for p in scored) / total_weight, 1)
    return HealthResult(hi, categorize(hi), scored, missing)
