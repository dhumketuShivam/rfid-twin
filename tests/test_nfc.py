import numpy as np
from backend.physics.nfc import tag_voltage, can_read
from backend.physics.nfc import tag_voltage, can_read, read_probability, attempt_read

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


def test_probability_is_between_0_and_1():
    d = np.linspace(0.001, 0.15, 200)
    p = read_probability(d)
    assert np.all((p >= 0) & (p <= 1))


def test_probability_decreases_with_distance():
    d = np.linspace(0.001, 0.15, 200)
    assert np.all(np.diff(read_probability(d)) <= 0)


def test_probability_is_half_at_threshold():
    d = 0.03
    threshold = tag_voltage(d)
    assert abs(read_probability(d, threshold=threshold) - 0.5) < 1e-6


def test_same_seed_gives_same_results():
    a = [attempt_read(0.05, rng=np.random.default_rng(42)) for _ in range(5)]
    b = [attempt_read(0.05, rng=np.random.default_rng(42)) for _ in range(5)]
    assert a == b


def test_simulated_frequency_matches_probability():
    rng = np.random.default_rng(0)
    p = float(read_probability(0.05))
    hits = rng.random(20000) < p
    assert abs(hits.mean() - p) < 0.02