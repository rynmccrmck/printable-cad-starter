from pathlib import Path
from math import isfinite
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def read_toml(path):
    with (ROOT / path).open("rb") as stream:
        return tomllib.load(stream)


def print_setup(nozzle=None, calibration=None):
    machine = read_toml("printer/u1.toml")
    profiles = read_toml("printer/calibration.toml")
    nozzle = machine["machine"]["nozzle_mm"] if nozzle is None else nozzle
    if not isfinite(nozzle) or nozzle <= 0:
        raise ValueError("Nozzle diameter must be positive and finite")
    values = dict(profiles["assumed"])
    if calibration:
        measured = profiles.get("measured", {}).get(calibration)
        if not measured:
            raise ValueError(f"Unknown measured profile {calibration!r}")
        if measured["nozzle_mm"] != nozzle:
            raise ValueError("Measured profile nozzle differs from the requested nozzle")
        values.update(measured)
    return machine, nozzle, values
