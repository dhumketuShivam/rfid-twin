import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (ConfusionMatrixDisplay, classification_report,
                             precision_recall_fscore_support)
from sklearn.model_selection import train_test_split

from backend.ml.models import (is_anomaly, load_dataset,
                               train_anomaly_detector, train_classifier)

X, y = load_dataset("data/sessions.csv")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=0)
labels = ["normal", "relay", "replay", "skimming"]
is_attack = (y_test != "normal").to_numpy()

# --- 1. Supervised: which scenario is it? ---------------------------------
classifier = train_classifier(X_train, y_train)
predicted = classifier.predict(X_test)
print("=== Random Forest classifier ===")
print(classification_report(y_test, predicted, digits=3))

ConfusionMatrixDisplay.from_predictions(y_test, predicted, cmap="Blues")
plt.title("Random Forest: confusion matrix")
plt.savefig("docs/confusion_matrix.png", dpi=150, bbox_inches="tight")

# --- 2. Unsupervised: trained on NORMAL sessions only ----------------------
rates = {}
for use_logs in (False, True):
    detector = train_anomaly_detector(X_train[y_train == "normal"], log_features=use_logs)
    flagged = is_anomaly(detector, X_test)
    precision, recall, f1, _ = precision_recall_fscore_support(
        is_attack, flagged, average="binary")
    name = "with log features" if use_logs else "raw features"
    print(f"=== Isolation Forest, {name} ===")
    print(f"precision {precision:.3f}  recall {recall:.3f}  F1 {f1:.3f}")
    rates[name] = [flagged[(y_test == label).to_numpy()].mean() for label in labels]
    for label, rate in zip(labels, rates[name]):
        print(f"  {label:9s} flagged {rate:.3f}")

# --- 3. Compare per scenario -----------------------------------------------
x = np.arange(len(labels))
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(x - 0.2, rates["raw features"], 0.4, label="raw features")
ax.bar(x + 0.2, rates["with log features"], 0.4, label="with log features")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Share of sessions flagged")
ax.set_title("Isolation Forest: effect of log-scaled features")
ax.legend()
ax.grid(True, axis="y")
plt.savefig("docs/anomaly_detection.png", dpi=150, bbox_inches="tight")
plt.show()