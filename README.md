# Multimodal Emotion Recognition

A research-oriented portfolio project exploring **acted speech emotion classification** and feature-level fusion with filename-derived spoken words. Built with Python, librosa, scikit-learn, Flask, and React/TypeScript.

This is a dataset-label classification experiment, not an assessment of a person's actual emotions, mental health, intentions or suitability for employment. Use only recordings you are authorized to analyze.

## Overview

- Speech: extract 13 mean MFCC features from a short WAV clip and classify with Random Forest.
- Text baseline: show the class prior and abstain. The supplied words are not meaningful sentiment transcripts.
- Fusion: combine acoustic features with one-hot encoding of a single word. Unknown words are ignored by the fitted encoder.
- API and dashboard: mode selection, WAV preview, class scores, and explicit limitations.

## Reproducible evaluation

The existing processed arrays contain **2,800 samples, 200 words and seven classes**. Every word appears twice in each of the seven classes. The speech/fusion feature arrays, text encoding and labels align with the supplied CSV; there is no original per-record speaker/file manifest to independently verify all pairings.

The new evaluation holds out 40 distinct words (560 samples), trains on 160 words (2,240 samples), fits preprocessing on the training split only, and compares both models with a majority-class baseline.

| Model | Accuracy | Balanced accuracy | Macro F1 |
|---|---:|---:|---:|
| Majority baseline | 14.29% | 14.29% | 0.0357 |
| Speech | 93.93% | 93.93% | 0.9395 |
| Fusion | 94.46% | 94.46% | 0.9447 |

Source: [results/word_holdout.json](results/word_holdout.json). Fusion's 0.53 percentage-point gain does not demonstrate useful text information: all held-out words are unknown to the encoder. This is a word-group holdout, **not a speaker-disjoint evaluation**. No real-world accuracy or calibrated emotion probability is established. The older report, images, accuracy tables, neural-network scripts and binary models remain archived in their original paths for historical context; the new demo and results supersede their claims.

## Architecture

```mermaid
flowchart LR
    A[WAV] --> B[Decode, trim, 13 mean MFCCs]
    C[Spoken word] --> D[One-hot encoder]
    B --> E[Speech Random Forest]
    B --> F[Fusion Random Forest]
    D --> F
    C --> G[Text prior / abstain]
    E --> H[Flask JSON API]
    F --> H
    G --> H
    H --> I[React dashboard]
```

## Quick start

Tested locally on Python 3.12 and the committed frontend dependency lockfile. Requires Python 3.11+ and Node.js 18+.

From the repository root:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python evaluate.py
python app.py
```

`evaluate.py` regenerates the metrics and a local, ignored model bundle at `models/runtime/demo_models.joblib`. The application uses this reproducible bundle (the evaluated training partition), not the old pickled models. Never load an untrusted joblib/pickle file.

Open http://127.0.0.1:5000 for the simple demo, or run the React frontend in another terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. Vite proxies prediction requests to Flask. For a single-server build, run `npm run build` in `frontend/`; Flask serves the built dashboard and its assets. A separately hosted frontend can set `VITE_API_URL` and the backend's exact `FRONTEND_ORIGIN`.

## Tests

```bash
python -m unittest discover -s tests -v
cd frontend
npm run build
npx tsc --noEmit
```

The Python suite requires a generated demo artifact (run `python evaluate.py` first).

## API

- `GET /health` — liveness and whether the local artifact exists.
- `POST /predict` — multipart form: `mode` (speech/text/fusion), `audio_file` (speech/fusion WAV), `text_input` (text/fusion single English word).
- WAV limits: up to 8 MiB, 0.15–30 seconds, mono/stereo, 8–96 kHz. Corrupt/silent audio is rejected. Audio is decoded in memory and not deliberately persisted. Model scores are not calibrated.

The server serves approved frontend assets only, not the source tree, datasets, or model binaries. Cross-origin access is opt-in.

## Repository structure

| Path | Purpose |
|---|---|
| `evaluate.py` | Data checks, grouped evaluation and local demo model generation |
| `app.py` | Flask API |
| `frontend/` | React + TypeScript interface |
| `data/processed/` | Original processed features and labels |
| `models/`, `notebooks/` | Original research and training scripts/artifacts |
| `results/word_holdout.json` | Verified new evaluation |
| `tests/` | API and data regression tests |

## Limitations and future work

The TESS recordings are acted speech; filename words do not label sentiment. Real multimodal work would need actual paired transcripts, verified speaker/file metadata, a speaker-disjoint evaluation and out-of-domain validation. Review original dataset redistribution permissions before sharing the repository or redistributing recordings. Legacy research/report scripts have additional optional dependencies and have not been revalidated in this revision.

**Author:** Veena Sahithi Gummidelli · [GitHub](https://github.com/Veena2708)
