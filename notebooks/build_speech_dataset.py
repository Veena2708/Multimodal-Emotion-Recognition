import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
import librosa

DATASET_PATH = "data/raw/TESS"

X = []
y = []

# Loop through emotion folders
for folder in os.listdir(DATASET_PATH):

    folder_path = os.path.join(DATASET_PATH, folder)

    if os.path.isdir(folder_path):

        # Extract emotion label
        emotion = folder.split("_")[-1].lower()

        # Fix inconsistent names
        if emotion == "pleasant":
            emotion = "surprise"

        if emotion == "surprised":
            emotion = "surprise"

        # Loop through audio files
        for file in os.listdir(folder_path):

            if file.endswith(".wav"):

                file_path = os.path.join(folder_path, file)

                try:
                    # Load audio
                    signal, sr = librosa.load(file_path, sr=22050)

                    # Trim silence
                    signal, _ = librosa.effects.trim(signal)

                    # Extract MFCCs
                    mfccs = librosa.feature.mfcc(
                        y=signal,
                        sr=sr,
                        n_mfcc=13
                    )

                    # Take mean across time axis
                    mfccs = np.mean(mfccs.T, axis=0)

                    # Store
                    X.append(mfccs)
                    y.append(emotion)

                except Exception as e:
                    print("Error processing:", file_path)
                    print(e)

# Convert to numpy arrays
X = np.array(X)
y = np.array(y)

print("Feature Shape:", X.shape)
print("Labels Shape:", y.shape)

print("\nEmotion Distribution:")

unique, counts = np.unique(y, return_counts=True)

for emotion, count in zip(unique, counts):
    print(emotion, ":", count)
    
# Create processed folder
os.makedirs("data/processed", exist_ok=True)

# Save features and labels
np.save("data/processed/X_speech.npy", X)
np.save("data/processed/y_speech.npy", y)

print("\nDataset saved successfully!")