import pandas as pd

from backend.ml.models import is_anomaly, train_anomaly_detector, train_classifier
from backend.simulation.scenarios import FEATURES, generate_dataset


class Detector:
    """Trains both models once, then analyses sessions one at a time."""

    def __init__(self, n_per_class=500, seed=0):
        df = pd.DataFrame(generate_dataset(n_per_class=n_per_class, seed=seed))
        X, y = df[FEATURES], df["label"]
        self.classifier = train_classifier(X, y)
        self.anomaly = train_anomaly_detector(X[y == "normal"])

    def analyze(self, features):
        X = pd.DataFrame([features])[FEATURES]
        probabilities = self.classifier.predict_proba(X)[0]
        best = probabilities.argmax()
        return {
            "predicted_label": str(self.classifier.classes_[best]),
            "confidence": float(probabilities[best]),
            "is_anomaly": bool(is_anomaly(self.anomaly, X)[0]),
            "anomaly_score": float(-self.anomaly.score_samples(X)[0]),
        }