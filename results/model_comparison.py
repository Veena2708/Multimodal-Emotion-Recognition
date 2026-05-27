import matplotlib.pyplot as plt

# Model names
models = [
    "Speech RF",
    "Speech BiLSTM",
    "Text LSTM",
    "Fusion Model"
]

# Accuracies
accuracies = [
    95.0,
    98.75,
    14.0,
    95.35
]

# Plot
plt.figure(figsize=(10, 6))

bars = plt.bar(
    models,
    accuracies
)

# Labels
plt.ylabel("Accuracy (%)")
plt.xlabel("Models")

plt.title("Emotion Recognition Model Comparison")

# Add accuracy values
for bar, acc in zip(bars, accuracies):

    plt.text(
        bar.get_x() + bar.get_width()/2,
        bar.get_height() + 1,
        f"{acc:.2f}%",
        ha='center'
    )

# Save plot
plt.savefig(
    "Results/plots/model_comparison.png"
)

print("Model comparison graph saved!")