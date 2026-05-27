import warnings
warnings.filterwarnings("ignore")

import os
import joblib
import torch
import numpy as np
import librosa

from pathlib import Path

class TextLSTM(torch.nn.Module):
    def __init__(self, vocab_size, embedding_dim=64, hidden_size=128, num_classes=7):
        super().__init__()
        self.embedding = torch.nn.Embedding(num_embeddings=vocab_size + 1, embedding_dim=embedding_dim)
        self.lstm = torch.nn.LSTM(input_size=embedding_dim, hidden_size=hidden_size, batch_first=True)
        self.fc = torch.nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        x = self.embedding(x)
        output, (hidden, cell) = self.lstm(x)
        out = self.fc(hidden[-1])
        return out

# Load model info
info = joblib.load("models/text_pipeline/text_label_info.pkl")
vocab = info["vocab"]
classes = info["classes"]

# Load model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = TextLSTM(vocab_size=len(vocab)).to(device)
model.load_state_dict(torch.load("models/text_pipeline/text_emotion_model.pth", map_location=device))
model.eval()

# Example sample from the dataset
audio_path = "data/raw/TESS/OAF_happy/OAF_back_happy.wav"
word = Path(audio_path).stem.split("_")[1].lower()

if word not in vocab:
    print(f"Warning: word '{word}' is not in vocabulary. Using unknown token 0.")
text_token = vocab.get(word, 0)

input_tensor = torch.tensor([[text_token]], dtype=torch.long).to(device)

with torch.no_grad():
    output = model(input_tensor)
    predicted = torch.argmax(output, dim=1).item()

print("Input word:", word)
print("Predicted Emotion:", classes[predicted])
