"""Copy into the fixed SunTech test tree for the follow-up intervention."""

import pytest
from app.domain.hesap.pil import pil_simule_et
from app.domain.varliklar import PilGirdisi


@pytest.mark.parametrize("capacity", [0.0, 2.0])
def test_no_production_has_zero_self_consumption(capacity):
    result, charge, discharge = pil_simule_et(
        [0.0], [1.0], PilGirdisi(kapasite_kwh=capacity), 100.0
    )
    assert result.pilli_oz_tuketim_orani == 0.0
    assert charge == discharge == [0.0]


def test_surplus_then_demand_delivers_round_trip_energy():
    battery = PilGirdisi(kapasite_kwh=2.0, guc_kw=2.0, verim=0.81)
    _, charge, discharge = pil_simule_et([2.0, 0.0], [0.0, 2.0], battery, 100.0)
    assert charge == pytest.approx([2.0, 0.0])
    assert discharge == pytest.approx([0.0, 2.0 * 0.81])
