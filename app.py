import csv
import os
import string
import tempfile

import joblib
import librosa
import numpy as np
from flask import Flask, jsonify, redirect, request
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


def prediction_response(model, features, mode):
    if model is None:
        return jsonify({"error": f"The {mode} model is unavailable."}), 503

    prediction = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    confidence = float(np.max(probabilities))
    return jsonify({
        "emotion": str(prediction),
        "confidence": confidence,
        "mode": mode,
    })


speech_model = load_joblib_model(SPEECH_MODEL_PATH)
fusion_model = load_joblib_model(FUSION_MODEL_PATH)
text_model, text_vocab, text_label_encoder = build_text_model()


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = os.environ.get(
        "FRONTEND_ORIGIN", "*"
    )
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/predict", methods=["GET", "POST", "OPTIONS"])
def predict():
    if request.method == "OPTIONS":
        return "", 204
    if request.method == "GET":
        return redirect("/")

    mode = request.form.get("mode", "speech")
    if mode == "text":
        text_input = request.form.get("text_input", "").strip()
        if not text_input:
            return jsonify({"error": "Enter text to analyze."}), 400
        if text_model is None or text_label_encoder is None:
            return jsonify({"error": "The text model is unavailable."}), 503

        feature = np.array([[text_to_feature(text_input)]], dtype=np.int64)
        label_id = text_model.predict(feature)[0]
        prediction = text_label_encoder.inverse_transform([label_id])[0]
        confidence = float(np.max(text_model.predict_proba(feature)[0]))
        return jsonify({
            "emotion": str(prediction),
            "confidence": confidence,
            "mode": mode,
        })

    if mode not in {"speech", "fusion"}:
        return jsonify({"error": "Mode must be 'speech', 'fusion', or 'text'."}), 400

    audio_file = request.files.get("audio_file")
    if not audio_file or not allowed_file(audio_file.filename or ""):
        return jsonify({"error": "Upload a WAV audio file."}), 400
    model = fusion_model if mode == "fusion" else speech_model
    if model is None:
        return jsonify({"error": f"The {mode} model is unavailable."}), 503
    text_input = request.form.get("text_input", "").strip()
    if mode == "fusion" and not text_input:
        return jsonify({"error": "Enter text for fusion analysis."}), 400

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as audio:
            temporary_path = audio.name
            audio_file.save(audio)

        features = extract_speech_features(temporary_path)
        if mode == "fusion":
            token_value = text_to_feature(text_input)
            features = np.concatenate([features, [[token_value]]], axis=1)
        return prediction_response(model, features, mode)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)


if __name__ == "__main__":
    print("Speech model loaded:", speech_model is not None)
    print("Fusion model loaded:", fusion_model is not None)
    print("Text model ready:", text_model is not None)

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
    )
