import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
import librosa

DATASET_PATH = "data/raw/TESS"

X = []
y = []

MAX_PAD_LEN = 100

for folder in os.listdir(DATASET_PATH):

    folder_path = os.path.join(DATASET_PATH, folder)

    if os.path.isdir(folder_path):

        emotion = folder.split("_")[-1].lower()

        if emotion == "pleasant":
            emotion = "surprise"

        if emotion == "surprised":
            emotion = "surprise"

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

                    # Pad or truncate
                    if mfccs.shape[1] < MAX_PAD_LEN:

                        pad_width = MAX_PAD_LEN - mfccs.shape[1]

                        mfccs = np.pad(
                            mfccs,
                            pad_width=((0, 0), (0, pad_width)),
                            mode='constant'
                        )

                    else:
                        mfccs = mfccs[:, :MAX_PAD_LEN]

                    X.append(mfccs)
                    y.append(emotion)

                except Exception as e:
                    print("Error:", file_path)
                    print(e)

X = np.array(X)
y = np.array(y)

print("X Shape:", X.shape)
print("y Shape:", y.shape)

# Save
os.makedirs("data/processed", exist_ok=True)

np.save("data/processed/X_sequence.npy", X)
np.save("data/processed/y_sequence.npy", y)

print("\nSequential dataset saved!")