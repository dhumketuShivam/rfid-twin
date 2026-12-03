import numpy as np
from backend.simulation.scenarios import FEATURES, SCENARIOS, generate_dataset


def rows_of(rows, label):
    return [r for r in rows if r["label"] == label]


def mean_of(rows, label, feature):
    return np.mean([r[feature] for r in rows_of(rows, label)])


def test_dataset_has_balanced_classes():
    rows = generate_dataset(n_per_class=50, seed=1)
    assert len(rows) == 50 * len(SCENARIOS)
    for label in SCENARIOS:
        assert len(rows_of(rows, label)) == 50


def test_rows_contain_all_features_and_valid_values():
    for r in generate_dataset(n_per_class=20, seed=2):
        assert all(f in r for f in FEATURES)
        assert 0 < r["success_rate"] <= 1
        assert r["mean_voltage"] > 0


def test_same_seed_gives_same_dataset():
    assert generate_dataset(20, seed=3) == generate_dataset(20, seed=3)


def test_relay_adds_response_delay_and_jitter():
    rows = generate_dataset(n_per_class=200, seed=4)
    assert mean_of(rows, "relay", "mean_rt_us") > mean_of(rows, "normal", "mean_rt_us")
    assert mean_of(rows, "relay", "std_rt_us") > mean_of(rows, "normal", "std_rt_us")


def test_replay_is_unnaturally_stable():
    rows = generate_dataset(n_per_class=200, seed=5)
    assert mean_of(rows, "replay", "std_rt_us") < mean_of(rows, "normal", "std_rt_us")
    assert mean_of(rows, "replay", "std_voltage") < mean_of(rows, "normal", "std_voltage")


def test_skimming_has_weak_signal_and_many_failures():
    rows = generate_dataset(n_per_class=200, seed=6)
    assert mean_of(rows, "skimming", "mean_voltage") < mean_of(rows, "normal", "mean_voltage")
    assert mean_of(rows, "skimming", "success_rate") < mean_of(rows, "normal", "success_rate")