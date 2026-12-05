import pandas as pd
from sklearn.model_selection import train_test_split

from backend.ml.models import is_anomaly, train_anomaly_detector, train_classifier
from backend.simulation.scenarios import FEATURES, generate_dataset


def split_data():
    df = pd.DataFrame(generate_dataset(n_per_class=200, seed=0))
    X, y = df[FEATURES], df["label"]
    return train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)


def test_classifier_beats_chance_by_a_lot():
    X_train, X_test, y_train, y_test = split_data()
    model = train_classifier(X_train, y_train)
    accuracy = (model.predict(X_test) == y_test).mean()
    assert accuracy > 0.9          # chance would be 0.25


def test_anomaly_detector_flags_attacks_more_than_normal_sessions():
    X_train, X_test, y_train, y_test = split_data()
    detector = train_anomaly_detector(X_train[y_train == "normal"])
    flagged = is_anomaly(detector, X_test)
    attack_rate = flagged[(y_test != "normal").to_numpy()].mean()
    normal_rate = flagged[(y_test == "normal").to_numpy()].mean()
    assert attack_rate > 0.3
    assert normal_rate < 0.1
    assert attack_rate > 5 * normal_rate


def test_anomaly_detector_returns_one_flag_per_session():
    X_train, X_test, y_train, _ = split_data()
    detector = train_anomaly_detector(X_train[y_train == "normal"])
    assert is_anomaly(detector, X_test).shape == (len(X_test),)