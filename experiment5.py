import matplotlib.pyplot as plt
from sklearn.metrics import (ConfusionMatrixDisplay, classification_report,
                             precision_recall_fscore_support)
from sklearn.model_selection import train_test_split

from backend.ml.models import (is_anomaly, load_dataset,
                               train_anomaly_detector, train_classifier)

X, y = load_dataset("data/sessions.csv")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=0)

# --- 1. Supervised: which scenario is it? ---------------------------------
classifier = train_classifier(X_train, y_train)
predicted = classifier.predict(X_test)
print("=== Random Forest classifier ===")
print(classification_report(y_test, predicted, digits=3))

ConfusionMatrixDisplay.from_predictions(y_test, predicted, cmap="Blues")
plt.title("Random Forest: confusion matrix")
plt.savefig("docs/confusion_matrix.png", dpi=150, bbox_inches="tight")

# --- 2. Unsupervised: trained on NORMAL sessions only ----------------------
detector = train_anomaly_detector(X_train[y_train == "normal"])
flagged = is_anomaly(detector, X_test)
is_attack = (y_test != "normal").to_numpy()

precision, recall, f1, _ = precision_recall_fscore_support(
    is_attack, flagged, average="binary")
print("=== Isolation Forest (attack vs normal) ===")
print(f"precision {precision:.3f}  recall {recall:.3f}  F1 {f1:.3f}")
print("Share of sessions flagged, per scenario:")
for label in ["normal", "relay", "replay", "skimming"]:
    mask = (y_test == label).to_numpy()
    print(f"  {label:9s} {flagged[mask].mean():.3f}")

plt.show()