import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from backend.simulation.scenarios import FEATURES


def load_dataset(path):
    """Read the sessions CSV and return (features, labels)."""
    df = pd.read_csv(path)
    return df[FEATURES], df["label"]


def train_classifier(X, y, seed=0):
    """Supervised model: names the scenario (normal / relay / replay / skimming)."""
    model = RandomForestClassifier(n_estimators=200, random_state=seed)
    return model.fit(X, y)


def train_anomaly_detector(X_normal, contamination=0.02, seed=0):
    """Unsupervised model: learns what 'normal' looks like, flags the rest.

    contamination is the share of normal sessions we accept to flag by mistake.
    """
    model = make_pipeline(
        StandardScaler(),
        IsolationForest(n_estimators=200, contamination=contamination, random_state=seed),
    )
    return model.fit(X_normal)


def is_anomaly(model, X):
    """True for sessions the anomaly detector considers abnormal."""
    return model.predict(X) == -1