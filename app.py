import csv
import os
import string
from pathlib import Path

import joblib
import librosa
import numpy as np
from flask import Flask, redirect, render_template_string, request
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"wav"}
SPEECH_MODEL_PATH = "models/speech_pipeline/speech_emotion_model.pkl"
FUSION_MODEL_PATH = "models/fusion_pipeline/fusion_model.pkl"
TEXT_DATA_CSV = "data/processed/text_dataset.csv"

app = Flask(__name__, static_folder='.', static_url_path='')
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
app.secret_key = "emotion-recognition-demo"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

speech_model = None
fusion_model = None
text_model = None
text_vocab = {}
text_label_encoder = None


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_joblib_model(path):
    if os.path.exists(path):
        return joblib.load(path)
    return None


def build_text_model():
    if not os.path.exists(TEXT_DATA_CSV):
        return None, {}, None

    words = []
    labels = []

    with open(TEXT_DATA_CSV, "r", encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            token = row.get("text", "").strip().lower()
            if token:
                words.append(token)
                labels.append(row.get("emotion", "").strip().lower())

    if not words or not labels:
        return None, {}, None

    vocab = {word: idx + 1 for idx, word in enumerate(sorted(set(words)))}
    label_encoder = LabelEncoder().fit(labels)
    y = label_encoder.transform(labels)
    X = np.array([[vocab[word]] for word in words], dtype=np.int64)

    model = RandomForestClassifier(n_estimators=200, random_state=42)
    model.fit(X, y)

    return model, vocab, label_encoder


def extract_speech_features(audio_path):
    signal, sr = librosa.load(audio_path, sr=22050)
    signal, _ = librosa.effects.trim(signal)
    mfccs = librosa.feature.mfcc(y=signal, sr=sr, n_mfcc=13)
    return np.mean(mfccs.T, axis=0).reshape(1, -1)


def normalize_text(text):
    value = text.strip().lower()
    value = value.translate(str.maketrans("", "", string.punctuation))
    return value.split()[0] if value else ""


def text_to_feature(text):
    token = normalize_text(text)
    return text_vocab.get(token, 0)


def predict_text(text):
    if text_model is None or text_label_encoder is None:
        return None
    feature = np.array([[text_to_feature(text)]], dtype=np.int64)
    label_id = text_model.predict(feature)[0]
    return text_label_encoder.inverse_transform([label_id])[0]


def predict_speech(audio_path):
    if speech_model is None:
        return None
    features = extract_speech_features(audio_path)
    return speech_model.predict(features)[0]


def predict_fusion(audio_path, text):
    if fusion_model is None:
        return None
    speech_features = extract_speech_features(audio_path)
    token_value = text_to_feature(text)
    fusion_features = np.concatenate([speech_features, [[token_value]]], axis=1)
    return fusion_model.predict(fusion_features)[0]
speech_model = load_joblib_model(SPEECH_MODEL_PATH)
fusion_model = load_joblib_model(FUSION_MODEL_PATH)
text_model, text_vocab, text_label_encoder = build_text_model()


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "POST":
        mode = request.form.get("mode", "speech")
        text_input = request.form.get("text_input", "").strip()
        audio_file = request.files.get("audio_file")
        result = None
        warning = None
        audio_path = None

        if mode in {"speech", "fusion"}:
            if audio_file and allowed_file(audio_file.filename):
                filename = os.path.join(app.config["UPLOAD_FOLDER"], os.path.basename(audio_file.filename))
                audio_file.save(filename)
                audio_path = filename
            else:
                warning = "Please upload a valid WAV audio file for speech or fusion prediction."

        if mode == "text":
            if not text_input:
                warning = "Please enter a spoken word for text-only prediction."
            else:
                result = predict_text(text_input)

        if mode == "speech" and warning is None:
            result = predict_speech(audio_path)

        if mode == "fusion" and warning is None:
            if not text_input:
                warning = "Please enter a spoken word for fusion prediction."
            else:
                result = predict_fusion(audio_path, text_input)

        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

        if warning:
            return render_template_string(
                """
                <!doctype html>
                <html lang="en">
                <head><meta charset="utf-8"><title>Prediction Result</title></head>
                <body>
                  <h1>Prediction Warning</h1>
                  <p>{{ warning }}</p>
                  <p><a href="/">Back to Project Page</a></p>
                </body>
                </html>
                """,
                warning=warning,
            )

        if result is None:
            result = "Model unavailable or input was invalid."

        return render_template_string(
            """
            <!doctype html>
            <html lang="en">
            <head>
              <meta charset="utf-8">
              <title>Prediction Result</title>
              <style>
                body { font-family: Arial, sans-serif; margin: 2rem; background: #f4f7fb; color: #1f2d46; }
                .card { background: white; border-radius: 18px; padding: 2rem; border: 1px solid #d9e2ef; max-width: 680px; margin: auto; box-shadow: 0 20px 50px rgba(23,43,77,0.08); }
                a { color: #2c6fc9; }
              </style>
            </head>
            <body>
              <div class="card">
                <h1>Prediction Result</h1>
                <p><strong>Mode:</strong> {{ mode }}</p>
                <p><strong>Prediction:</strong> {{ result }}</p>
                <p><a href="/">Back to Project Page</a></p>
              </div>
            </body>
            </html>
            """,
            mode=mode,
            result=result,
        )

    return redirect("/")


if __name__ == "__main__":
    speech_model = load_joblib_model(SPEECH_MODEL_PATH)
    fusion_model = load_joblib_model(FUSION_MODEL_PATH)
    text_model, text_vocab, text_label_encoder = build_text_model()

    print("Speech model loaded:", speech_model is not None)
    print("Fusion model loaded:", fusion_model is not None)
    print("Text model ready:", text_model is not None)

    app.run(host="0.0.0.0", port=5000, debug=True)
