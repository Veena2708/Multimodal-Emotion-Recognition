import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

# Load dataset
df = pd.read_csv(
    "data/processed/text_dataset.csv"
)

print(df.head())

# Text & labels
texts = df["text"].values
labels = df["emotion"].values

# Build vocabulary
vocab = {}

index = 1

for word in texts:

    if word not in vocab:

        vocab[word] = index
        index += 1

# Convert words to integers
X = []

for word in texts:

    X.append(vocab[word])

X = np.array(X)

# Reshape
X = X.reshape(-1, 1)

# Encode labels
encoder = LabelEncoder()

y = encoder.fit_transform(labels)

print("\nVocabulary Size:", len(vocab))

print("\nSample Encoding:")
print(texts[0], "->", X[0])

print("\nInput Shape:", X.shape)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining Shape:", X_train.shape)
print("Testing Shape:", X_test.shape)

# Save processed arrays
np.save("data/processed/X_text.npy", X)
np.save("data/processed/y_text.npy", y)

print("\nText preprocessing completed!")