import pytest

from app.health.parameters import ParameterSpec
from app.health.scoring import categorize, compute_health_index, score_parameter
from app.models import EquipmentType

HIGHER = ParameterSpec("ir", "MΩ", good=1000, bad=100, weight=1)
LOWER = ParameterSpec("pd", "pC", good=10, bad=500, weight=1)


@pytest.mark.parametrize(
    ("spec", "value", "expected"),
    [
        (HIGHER, 1000, 100),
        (HIGHER, 5000, 100),
        (HIGHER, 100, 0),
        (HIGHER, 550, 50),
        (LOWER, 10, 100),
        (LOWER, 500, 0),
        (LOWER, 255, 50),
        (LOWER, 0, 100),
    ],
)
def test_score_parameter(spec, value, expected):
    assert score_parameter(spec, value) == expected


@pytest.mark.parametrize(
    ("hi", "label"), [(100, "iyi"), (80, "iyi"), (79.9, "orta"), (45, "zayif"), (10, "kritik")]
)
def test_categorize(hi, label):
    assert categorize(hi) == label


def test_weighted_average_and_missing():
    # IR=100 puan (ağırlık 3), PD=0 puan (ağırlık 4) -> 300/7 = 42.9
    result = compute_health_index(
        EquipmentType.generator, {"insulation_resistance": 2000, "partial_discharge": 1000}
    )
    assert result.health_index == 42.9
    assert result.category == "zayif"
    assert set(result.missing_parameters) == {
        "polarization_index",
        "tan_delta",
        "winding_temperature",
    }


def test_no_measurements_returns_none():
    result = compute_health_index(EquipmentType.cable_joint, {})
    assert result.health_index is None
    assert result.category is None
