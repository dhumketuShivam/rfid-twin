import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from backend.simulation.scenarios import FEATURES


def load_dataset(path):
    """Read the sessions CSV and return (features, labels)."""
    df = pd.read_csv(path)
    return df[FEATURES], df["label"]


def add_log_features(X):
    """Jitter spans several orders of magnitude, so add log-scaled versions."""
    X = X.copy()
    X["log_std_rt"] = np.log10(X["std_rt_us"] + 1e-3)
    X["log_std_v"] = np.log10(X["std_voltage"] + 1e-4)
    return X


def train_classifier(X, y, seed=0):
    """Supervised model: names the scenario (normal / relay / replay / skimming)."""
    model = RandomForestClassifier(n_estimators=200, random_state=seed)
    return model.fit(X, y)


def train_anomaly_detector(X_normal, contamination=0.02, seed=0, log_features=True):
    """Unsupervised model: learns what 'normal' looks like, flags the rest.

    contamination is the share of normal sessions we accept to flag by mistake.
    """
    steps = []
    if log_features:
        steps.append(FunctionTransformer(add_log_features))
    steps.append(StandardScaler())
    steps.append(IsolationForest(n_estimators=200, contamination=contamination,
                                 random_state=seed))
    return make_pipeline(*steps).fit(X_normal)


def is_anomaly(model, X):
    """True for sessions the anomaly detector considers abnormal."""
    return model.predict(X) == -1