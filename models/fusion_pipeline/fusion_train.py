import warnings
warnings.filterwarnings("ignore")

import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

import matplotlib.pyplot as plt
import seaborn as sns

# Load fusion dataset
X = np.load(
    "data/processed/X_fusion.npy"
)

y = np.load(
    "data/processed/y_fusion.npy"
)

print("Fusion Dataset Shape:", X.shape)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training Samples:", X_train.shape[0])
print("Testing Samples:", X_test.shape[0])

# Train model
model = RandomForestClassifier(
    n_estimators=300,
    random_state=42
)

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\nFusion Accuracy:", accuracy)

# Report
print("\nClassification Report:\n")

print(
    classification_report(
        y_test,
        y_pred
    )
)

# Save model
joblib.dump(
    model,
    "models/fusion_pipeline/fusion_model.pkl"
)

print("\nFusion model saved!")

# Confusion Matrix
cm = confusion_matrix(
    y_test,
    y_pred
)

plt.figure(figsize=(10, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt='d',
    cmap='Blues',
    xticklabels=np.unique(y),
    yticklabels=np.unique(y)
)

plt.xlabel("Predicted")
plt.ylabel("Actual")

plt.title("Fusion Model Confusion Matrix")

# Save plot
plt.savefig(
    "results/plots/fusion_confusion_matrix.png"
)

print("Fusion confusion matrix saved!")