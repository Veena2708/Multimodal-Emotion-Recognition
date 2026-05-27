import warnings
warnings.filterwarnings("ignore")

import os
import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import accuracy_score, classification_report

# Load text dataset
text_df = pd.read_csv("data/processed/text_dataset.csv")
texts = text_df["text"].astype(str).str.lower().values
labels = text_df["emotion"].values

# Build vocabulary from text tokens
vocab = {}
index = 1
for token in texts:
    if token not in vocab:
        vocab[token] = index
        index += 1

X = np.array([vocab[token] for token in texts], dtype=np.int64).reshape(-1, 1)

encoder = LabelEncoder()
y = encoder.fit_transform(labels)

print("Vocabulary Size:", len(vocab))
print("Input Shape:", X.shape)
print("Label Classes:", encoder.classes_)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

X_train = torch.tensor(X_train, dtype=torch.long)
X_test = torch.tensor(X_test, dtype=torch.long)

y_train = torch.tensor(y_train, dtype=torch.long)
y_test = torch.tensor(y_test, dtype=torch.long)

train_dataset = TensorDataset(X_train, y_train)
test_dataset = TensorDataset(X_test, y_test)

train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=32)

class TextLSTM(nn.Module):
    def __init__(self, vocab_size, embedding_dim=64, hidden_size=128, num_classes=7):
        super().__init__()
        self.embedding = nn.Embedding(num_embeddings=vocab_size + 1, embedding_dim=embedding_dim)
        self.lstm = nn.LSTM(input_size=embedding_dim, hidden_size=hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        x = self.embedding(x)
        output, (hidden, cell) = self.lstm(x)
        out = self.fc(hidden[-1])
        return out

model = TextLSTM(vocab_size=len(vocab)).to(torch.device("cuda" if torch.cuda.is_available() else "cpu"))
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

epochs = 20
for epoch in range(epochs):
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for inputs, labels_batch in train_loader:
        inputs = inputs.to(model.embedding.weight.device)
        labels_batch = labels_batch.to(model.embedding.weight.device)

        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, labels_batch)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        _, predicted = torch.max(outputs, 1)
        correct += (predicted == labels_batch).sum().item()
        total += labels_batch.size(0)

    accuracy = correct / total
    print(f"Epoch [{epoch+1}/{epochs}] Loss: {total_loss:.4f} Accuracy: {accuracy:.4f}")

model.eval()
all_preds = []
all_labels = []
with torch.no_grad():
    for inputs, labels_batch in test_loader:
        inputs = inputs.to(model.embedding.weight.device)
        outputs = model(inputs)
        _, predicted = torch.max(outputs, 1)
        all_preds.extend(predicted.cpu().numpy())
        all_labels.extend(labels_batch.numpy())

accuracy = accuracy_score(all_labels, all_preds)
print(f"\nText-Only Test Accuracy: {accuracy:.4f}")
print("\nClassification Report:\n")
print(classification_report(all_labels, all_preds))

os.makedirs("models/text_pipeline", exist_ok=True)

torch.save(model.state_dict(), "models/text_pipeline/text_emotion_model.pth")
joblib.dump({"vocab": vocab, "classes": encoder.classes_.tolist()}, "models/text_pipeline/text_label_info.pkl")

print("\nText model and label info saved!")
