import warnings
warnings.filterwarnings("ignore")

import os
import joblib
import numpy as np
import librosa
import pandas as pd

# Load fusion model
model = joblib.load("models/fusion_pipeline/fusion_model.pkl")

# Load text vocabulary mapping
text_df = pd.read_csv("data/processed/text_dataset.csv")
words = text_df["text"].astype(str).str.lower().unique()
vocab = {word: idx + 1 for idx, word in enumerate(sorted(words))}

# Example audio sample
audio_path = "data/raw/TESS/OAF_happy/OAF_back_happy.wav"
file_name = os.path.basename(audio_path)
word = file_name.replace(".wav", "").split("_")[1].lower()

# Speech feature extraction
signal, sr = librosa.load(audio_path, sr=22050)
signal, _ = librosa.effects.trim(signal)
mfccs = librosa.feature.mfcc(y=signal, sr=sr, n_mfcc=13)
mfccs = np.mean(mfccs.T, axis=0)

text_feature = vocab.get(word, 0)

fusion_feature = np.concatenate([mfccs, [text_feature]], axis=0).reshape(1, -1)

prediction = model.predict(fusion_feature)

print("Audio sample:", audio_path)
print("Extracted text token:", word)
print("Predicted Emotion:", prediction[0])
