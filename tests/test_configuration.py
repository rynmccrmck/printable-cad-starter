import pytest

from tools import config


def test_defaults_and_nozzle_override():
    machine, nozzle, values = config.print_setup()
    assert machine["machine"]["build_volume_mm"] == [270, 270, 270]
    assert nozzle == 0.4
    assert values["sliding_per_side_mm"] == 0.25
    assert config.print_setup(0.6)[1] == 0.6


@pytest.mark.parametrize("value", [0, -0.4, float("nan")])
def test_reject_invalid_nozzle(value):
    with pytest.raises(ValueError, match="positive and finite"):
        config.print_setup(value)


def test_use_measured_values_for_matching_setup(monkeypatch):
    read_toml = config.read_toml

    def with_measured_profile(path):
        data = read_toml(path)
        if path.endswith("calibration.toml"):
            data["measured"] = {"test": {"nozzle_mm": 0.4, "sliding_per_side_mm": 0.35}}
        return data

    monkeypatch.setattr(config, "read_toml", with_measured_profile)
    assert config.print_setup(calibration="test")[2]["sliding_per_side_mm"] == 0.35
    assert config.print_setup(calibration="test")[2]["minimum_wall_nozzle_widths"] == 3
    with pytest.raises(ValueError, match="differs"):
        config.print_setup(nozzle=0.6, calibration="test")
    with pytest.raises(ValueError, match="Unknown"):
        config.print_setup(calibration="missing")
