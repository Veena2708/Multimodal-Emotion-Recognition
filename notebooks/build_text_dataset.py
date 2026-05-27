import os
import pandas as pd

DATASET_PATH = "data/raw/TESS"

texts = []
labels = []

# Loop folders
for folder in os.listdir(DATASET_PATH):

    folder_path = os.path.join(DATASET_PATH, folder)

    if os.path.isdir(folder_path):

        emotion = folder.split("_")[-1].lower()

        # Fix inconsistent labels
        if emotion == "pleasant":
            emotion = "surprise"

        if emotion == "surprised":
            emotion = "surprise"

        # Loop audio files
        for file in os.listdir(folder_path):

            if file.endswith(".wav"):

                # Example:
                # OAF_back_angry.wav

                parts = file.replace(".wav", "").split("_")

                # Spoken word
                word = parts[1]

                texts.append(word)
                labels.append(emotion)

# Create dataframe
df = pd.DataFrame({
    "text": texts,
    "emotion": labels
})

print(df.head())

print("\nDataset Shape:", df.shape)

print("\nEmotion Distribution:")
print(df["emotion"].value_counts())

# Save CSV
os.makedirs("data/processed", exist_ok=True)

df.to_csv(
    "data/processed/text_dataset.csv",
    index=False
)

print("\nText dataset saved!")