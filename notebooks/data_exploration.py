import os

DATASET_PATH = "data/raw/TESS"

emotions = set()
total_files = 0

for folder in os.listdir(DATASET_PATH):

    folder_path = os.path.join(DATASET_PATH, folder)

    if os.path.isdir(folder_path):

        emotion = folder.split("_")[-1]
        emotions.add(emotion)

        files = os.listdir(folder_path)
        total_files += len(files)

print("Total audio files:", total_files)
print("Emotion classes:", emotions)