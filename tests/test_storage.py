import numpy as np

from backend.api.db import init_db, insert_session, list_sessions, stats_by_label
from backend.api.detection import Detector
from backend.simulation.scenarios import FEATURES, make_session


def sample(label, rng):
    row = make_session(label, rng)
    return {name: row[name] for name in FEATURES}


def test_detector_returns_expected_fields():
    detector = Detector(n_per_class=100)
    result = detector.analyze(sample("normal", np.random.default_rng(0)))
    assert set(result) == {"predicted_label", "confidence", "is_anomaly", "anomaly_score"}
    assert result["predicted_label"] in {"normal", "relay", "replay", "skimming"}
    assert 0 <= result["confidence"] <= 1


def test_detector_catches_an_obvious_replay_attack():
    detector = Detector(n_per_class=300)
    rng = np.random.default_rng(1)
    hits = sum(detector.analyze(sample("replay", rng))["predicted_label"] == "replay"
               for _ in range(20))
    assert hits >= 18


def test_database_roundtrip(tmp_path):
    path = str(tmp_path / "nested" / "test.db")
    init_db(path)                      # creates the folder and the table
    detector = Detector(n_per_class=100)
    rng = np.random.default_rng(2)

    ids = []
    for label in ["normal", "relay", "normal"]:
        features = sample(label, rng)
        ids.append(insert_session(path, features, detector.analyze(features), label))

    assert ids == [1, 2, 3]
    rows = list_sessions(path, limit=10)
    assert [r["id"] for r in rows] == [3, 2, 1]          # newest first
    assert stats_by_label(path)["normal"]["sessions"] == 2
    assert stats_by_label(path)["relay"]["sessions"] == 1


def test_list_sessions_respects_limit(tmp_path):
    path = str(tmp_path / "test.db")
    init_db(path)
    detector = Detector(n_per_class=100)
    rng = np.random.default_rng(3)
    for _ in range(5):
        features = sample("normal", rng)
        insert_session(path, features, detector.analyze(features), "normal")
    assert len(list_sessions(path, limit=2)) == 2


def test_stats_count_an_alert_when_either_model_flags_it(tmp_path):
    path = str(tmp_path / "test.db")
    init_db(path)
    features = {name: 1.0 for name in FEATURES}
    quiet = {"predicted_label": "normal", "confidence": 0.9,
             "is_anomaly": False, "anomaly_score": 0.4}
    classifier_only = {**quiet, "predicted_label": "skimming"}
    insert_session(path, features, quiet, "normal")
    insert_session(path, features, classifier_only, "skimming")

    stats = stats_by_label(path)
    assert stats["normal"]["flagged"] == 0
    assert stats["skimming"]["flagged"] == 1