import warnings
warnings.filterwarnings("ignore")

import librosa
import librosa.display
import matplotlib.pyplot as plt

# Audio path
audio_path = "data/raw/TESS/OAF_angry/OAF_back_angry.wav"

# Load audio
signal, sample_rate = librosa.load(audio_path, sr=22050)

# Trim silence
trimmed_signal, _ = librosa.effects.trim(signal, top_db=20)

# Extract MFCCs
mfccs = librosa.feature.mfcc(
    y=trimmed_signal,
    sr=sample_rate,
    n_mfcc=13
)

print("MFCC Shape:", mfccs.shape)

# Plot MFCCs
plt.figure(figsize=(12, 5))

librosa.display.specshow(
    mfccs,
    x_axis='time',
    sr=sample_rate
)

plt.colorbar()

plt.title("MFCC Features")

# Save plot instead of popup
plt.savefig("results/mfcc_plot.png")

print("MFCC plot saved!")