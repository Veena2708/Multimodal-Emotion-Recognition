import warnings
warnings.filterwarnings("ignore")

import numpy as np
import torch
import torch.nn as nn

from torch.utils.data import TensorDataset, DataLoader

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score

# Load dataset
X = np.load("data/processed/X_sequence.npy")
y = np.load("data/processed/y_sequence.npy")

# Reshape:
# (2800, 13, 100) -> (2800, 100, 13)

X = np.transpose(X, (0, 2, 1))

print("Input Shape:", X.shape)

# Normalize features
scaler = StandardScaler()

X_reshaped = X.reshape(-1, 13)

X_reshaped = scaler.fit_transform(X_reshaped)

X = X_reshaped.reshape(X.shape)

# Encode labels
encoder = LabelEncoder()

y = encoder.fit_transform(y)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Convert to tensors
X_train = torch.tensor(X_train, dtype=torch.float32)
X_test = torch.tensor(X_test, dtype=torch.float32)

y_train = torch.tensor(y_train, dtype=torch.long)
y_test = torch.tensor(y_test, dtype=torch.long)

# DataLoaders
train_dataset = TensorDataset(X_train, y_train)
test_dataset = TensorDataset(X_test, y_test)

train_loader = DataLoader(
    train_dataset,
    batch_size=32,
    shuffle=True
)

test_loader = DataLoader(
    test_dataset,
    batch_size=32
)

# Improved BiLSTM
class EmotionBiLSTM(nn.Module):

    def __init__(self):

        super().__init__()

        self.lstm = nn.LSTM(
            input_size=13,
            hidden_size=128,
            num_layers=2,
            batch_first=True,
            bidirectional=True,
            dropout=0.3
        )

        self.dropout = nn.Dropout(0.3)

        self.fc1 = nn.Linear(256, 64)

        self.relu = nn.ReLU()

        self.fc2 = nn.Linear(64, 7)

    def forward(self, x):

        output, (hidden, cell) = self.lstm(x)

        hidden = torch.cat(
            (hidden[-2], hidden[-1]),
            dim=1
        )

        x = self.dropout(hidden)

        x = self.fc1(x)

        x = self.relu(x)

        x = self.fc2(x)

        return x

# Device
device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Using device:", device)

# Model
model = EmotionBiLSTM().to(device)

criterion = nn.CrossEntropyLoss()

optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.001
)

# Training
epochs = 30

for epoch in range(epochs):

    model.train()

    total_loss = 0
    correct = 0
    total = 0

    for inputs, labels in train_loader:

        inputs = inputs.to(device)
        labels = labels.to(device)

        outputs = model(inputs)

        loss = criterion(outputs, labels)

        optimizer.zero_grad()

        loss.backward()

        optimizer.step()

        total_loss += loss.item()

        _, predicted = torch.max(outputs, 1)

        total += labels.size(0)

        correct += (predicted == labels).sum().item()

    train_accuracy = correct / total

    print(
        f"Epoch [{epoch+1}/{epochs}] "
        f"Loss: {total_loss:.4f} "
        f"Accuracy: {train_accuracy:.4f}"
    )

# Evaluation
model.eval()

all_preds = []
all_labels = []

with torch.no_grad():

    for inputs, labels in test_loader:

        inputs = inputs.to(device)

        outputs = model(inputs)

        _, predicted = torch.max(outputs, 1)

        all_preds.extend(predicted.cpu().numpy())
        all_labels.extend(labels.numpy())

# Final accuracy
test_accuracy = accuracy_score(
    all_labels,
    all_preds
)

print("\nFinal Test Accuracy:", test_accuracy)