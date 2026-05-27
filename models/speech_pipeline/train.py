import warnings
warnings.filterwarnings("ignore")

import os
import joblib
import numpy as np
import librosa
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

DATASET_PATH = "data/raw/TESS"

X = []
y = []

# Load dataset
for folder in os.listdir(DATASET_PATH):

    folder_path = os.path.join(DATASET_PATH, folder)

    if os.path.isdir(folder_path):

        emotion = folder.split("_")[-1].lower()

        # Fix labels
        if emotion == "pleasant":
            emotion = "surprise"

        if emotion == "surprised":
            emotion = "surprise"

        for file in os.listdir(folder_path):

            if file.endswith(".wav"):

                file_path = os.path.join(folder_path, file)

                try:
                    signal, sr = librosa.load(file_path, sr=22050)

                    signal, _ = librosa.effects.trim(signal)

                    mfccs = librosa.feature.mfcc(
                        y=signal,
                        sr=sr,
                        n_mfcc=13
                    )

                    mfccs = np.mean(mfccs.T, axis=0)

                    X.append(mfccs)
                    y.append(emotion)

                except Exception as e:
                    print("Error:", file_path)
                    print(e)

# Convert to arrays
X = np.array(X)
y = np.array(y)

print("Dataset Shape:", X.shape)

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
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", accuracy)

# Detailed report
print("\nClassification Report:\n")

print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model, "models/speech_pipeline/speech_emotion_model.pkl")

print("\nModel saved successfully!")
# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)

# Plot
plt.figure(figsize=(10, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt='d',
    cmap='Blues',
    xticklabels=np.unique(y),
    yticklabels=np.unique(y)
)

plt.xlabel("Predicted Label")
plt.ylabel("True Label")

plt.title("Speech Emotion Recognition Confusion Matrix")

# Save plot
plt.savefig("results/plots/confusion_matrix.png")

print("Confusion matrix saved!")