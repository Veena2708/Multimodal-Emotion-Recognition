import io
import unittest
from unittest.mock import patch
import wave

import numpy as np
from app import app, normalize_word
from evaluate import load_data, split_by_word


def wav(seconds=.4, silence=False):
    sr = 22050
    t = np.arange(int(sr * seconds)) / sr
    samples = np.zeros(len(t)) if silence else np.sin(2 * np.pi * 230 * t) * .3
    output = io.BytesIO()
    with wave.open(output, "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(sr)
        stream.writeframes((samples * 32767).astype("<i2").tobytes())
    output.seek(0)
    return output


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_word_groups(self):
        frame, labels = load_data()
        train, test = split_by_word(frame, labels)
        self.assertTrue(set(frame.iloc[train].word).isdisjoint(frame.iloc[test].word))
        self.assertEqual(len(test), 560)

    def test_private_paths(self):
        for path in ["/app.py", "/data/processed/text_dataset.csv", "/models/runtime/demo_models.joblib", "/.gitignore"]:
            self.assertEqual(self.c.get(path).status_code, 404)
        self.assertEqual(self.c.get("/").status_code, 200)

    def test_cors_not_open(self):
        response = self.c.get("/health", headers={"Origin": "https://untrusted.invalid"})
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    def test_invalid_modes_and_words(self):
        for data in [{"mode": "bad"}, {"mode": "text", "text_input": "two words"}, {"mode": "speech"}]:
            self.assertEqual(self.c.post("/predict", data=data).status_code, 400)
        self.assertEqual(normalize_word(" BACK "), "back")

    def test_invalid_audio(self):
        for audio in [io.BytesIO(b"not audio"), wav(silence=True), wav(seconds=.06)]:
            self.assertEqual(self.c.post("/predict", data={"mode":"speech", "audio_file":(audio, "sample.wav")}).status_code, 400)

    def test_text_abstains(self):
        r = self.c.post("/predict", data={"mode":"text", "text_input":"back"})
        self.assertEqual(r.status_code, 200, r.json)
        self.assertIsNone(r.json["emotion"])
        self.assertEqual(r.json["status"], "abstained")
        self.assertAlmostEqual(sum(r.json["scores"].values()), 1)

    def test_real_speech_and_fusion_inference(self):
        for mode in ["speech", "fusion"]:
            r = self.c.post("/predict", data={"mode":mode, "text_input":"unknownword", "audio_file":(wav(), "synthetic.wav")})
            self.assertEqual(r.status_code, 200, r.json)
            self.assertAlmostEqual(sum(r.json["scores"].values()), 1)
            self.assertIn(r.json["emotion"], r.json["scores"])
            if mode == "fusion": self.assertFalse(r.json["token_known"])
            self.assertEqual(r.headers["Cache-Control"], "no-store")

    @patch("app.load_models", side_effect=RuntimeError("private-details"))
    def test_sanitized_failure(self, mock):
        r = self.c.post("/predict", data={"mode":"text", "text_input":"back"})
        self.assertEqual(r.status_code, 503)
        self.assertNotIn(b"private-details", r.data)


if __name__ == "__main__":
    unittest.main()
