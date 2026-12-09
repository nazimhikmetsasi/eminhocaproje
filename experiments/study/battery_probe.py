"""Run in a SunTech snapshot. Print all outputs for a fixed input matrix."""

import json
from dataclasses import asdict
from itertools import product

from app.domain.hesap.pil import pil_simule_et
from app.domain.varliklar import PilGirdisi


def main():
    profiles = [
        ([], []),
        ([0.0], [1.0]),
        ([2.0, 0.0], [0.0, 2.0]),
        ([0.5, 3.5, 1.0], [1.0, 0.0, 4.0]),
        ([2.0, 7.0], [1.5]),
    ]
    outputs = []
    for (production, demand), capacity, efficiency, limit, savings in product(
        profiles,
        [0.0, 1.0, 4.0],
        [0.81, 1.0],
        [None, 0.0, 1.0],
        [None, 20.0],
    ):
        result, charge, discharge = pil_simule_et(
            production,
            demand,
            PilGirdisi(kapasite_kwh=capacity, verim=efficiency),
            100.0,
            pilsiz_tasarruf_tl=savings,
            sebeke_limit_kw=limit,
        )
        outputs.append([asdict(result), charge, discharge])
    print(json.dumps(outputs, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
