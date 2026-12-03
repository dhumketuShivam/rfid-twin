import numpy as np
from backend.physics.nfc import tag_voltage, can_read


def test_voltage_decreases_with_distance():
    d = np.linspace(0.001, 0.10, 100)
    v = tag_voltage(d)
    assert np.all(np.diff(v) < 0)


def test_perpendicular_tag_gets_no_voltage():
    assert tag_voltage(0.01, angle_deg=90) < 1e-6


def test_tilt_reduces_voltage():
    assert tag_voltage(0.02, angle_deg=60) < tag_voltage(0.02, angle_deg=0)


def test_close_tag_reads_and_far_tag_does_not():
    assert can_read(0.01)
    assert not can_read(0.10)


def test_read_range_is_realistic_for_nfc():
    d = np.linspace(0.001, 0.15, 2000)
    max_range = d[can_read(d)].max()
    assert 0.04 <= max_range <= 0.06   # 4-6 cm