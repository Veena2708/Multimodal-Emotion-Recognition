import numpy as np

# Load speech features
X_speech = np.load(
    "data/processed/X_speech.npy"
)

# Load text features
X_text = np.load(
    "data/processed/X_text.npy"
)

# Load labels
y = np.load(
    "data/processed/y_speech.npy"
)

print("Speech Shape:", X_speech.shape)
print("Text Shape:", X_text.shape)

# Combine features
X_fusion = np.concatenate(
    (X_speech, X_text),
    axis=1
)

print("Fusion Shape:", X_fusion.shape)

# Save fusion dataset
np.save(
    "data/processed/X_fusion.npy",
    X_fusion
)

np.save(
    "data/processed/y_fusion.npy",
    y
)

print("\nFusion dataset saved!")