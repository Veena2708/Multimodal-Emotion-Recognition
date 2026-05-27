import numpy as np
import matplotlib.pyplot as plt

from sklearn.manifold import TSNE
from sklearn.preprocessing import LabelEncoder

# Load speech dataset
X = np.load(
    "data/processed/X_speech.npy"
)

y = np.load(
    "data/processed/y_speech.npy"
)

print("Dataset Shape:", X.shape)

# Encode labels
encoder = LabelEncoder()

y_encoded = encoder.fit_transform(y)

# t-SNE
tsne = TSNE(
    n_components=2,
    random_state=42,
    perplexity=30
)

X_tsne = tsne.fit_transform(X)

print("t-SNE Shape:", X_tsne.shape)

# Plot
plt.figure(figsize=(12, 8))

scatter = plt.scatter(
    X_tsne[:, 0],
    X_tsne[:, 1],
    c=y_encoded
)
# Create legend manually
legend1 = plt.legend(
    *scatter.legend_elements(),
    title="Emotions"
)

plt.gca().add_artist(legend1)

plt.title("t-SNE Visualization of Emotion Clusters")

plt.xlabel("Dimension 1")
plt.ylabel("Dimension 2")

# Save plot
plt.savefig(
    "Results/plots/tsne_emotion_clusters.png"
)

print("t-SNE visualization saved!")