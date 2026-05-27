import warnings
warnings.filterwarnings("ignore")

import joblib
import numpy as np
import librosa

# Load trained model
model = joblib.load(
    "models/speech_pipeline/speech_emotion_model.pkl"
)

# Test audio file
audio_path = "data/raw/TESS/OAF_happy/OAF_back_happy.wav"

# Load audio
signal, sr = librosa.load(audio_path, sr=22050)

# Trim silence
signal, _ = librosa.effects.trim(signal)

# Extract MFCCs
mfccs = librosa.feature.mfcc(
    y=signal,
    sr=sr,
    n_mfcc=13
)

# Convert to fixed-size vector
mfccs = np.mean(mfccs.T, axis=0)

# Reshape for model
mfccs = mfccs.reshape(1, -1)

# Predict
prediction = model.predict(mfccs)

print("Predicted Emotion:", prediction[0])