# Multimodal Emotion Recognition Project

## Project Overview
This repository contains a polished emotion recognition project that compares three modalities:
- Speech-only emotion classification
- Text-only emotion classification
- Multimodal fusion of speech and text

It includes preprocessing scripts, model training and evaluation code, a Flask backend, and a separate React + Tailwind frontend UI.

## GitHub Repository
https://github.com/Veena2708/Multimodal-Emotion-Recognition

## Folder Structure
- `app.py` — Flask backend server and prediction API
- `requirements.txt` — Python dependency list for backend and report generation
- `README.md` — project setup and usage instructions
- `data/` — raw and processed dataset files
- `models/` — speech, text, and fusion model training/test code
- `notebooks/` — dataset construction and preprocessing scripts
- `results/` — generated reports, plots, and tables
- `generate_report.py` — generates the final DOCX report and outputs
- `frontend/` — React + Tailwind user interface for emotion prediction

## Requirements
1. Python 3.10+
2. Node.js 18+ and npm

### Python packages
Install backend dependencies with:

```powershell
python -m pip install -r requirements.txt
```

If `python-docx` is missing, install it with:

```powershell
python -m pip install python-docx
```

### Frontend packages
Install the frontend dependencies separately:

```powershell
cd frontend
npm install
```

## Running the Backend
From the project root:

```powershell
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

This starts the Flask prediction server and serves the legacy root UI.

## Running the Frontend
From the `frontend` folder:

```powershell
cd frontend
npm run dev
```

Then open:

```text
http://127.0.0.1:5173
```

The React application provides a polished audio upload interface and emotion result display.

## Generating the DOCX Report
To regenerate the Word report only:

```powershell
python generate_report.py
```

The generator now saves an updated copy as:

```text
results/Multimodal_Emotion_Recognition_Report_updated.docx
```

If you prefer the original filename for submission, open the updated DOCX in Word and save-as `Multimodal_Emotion_Recognition_Report.docx`.

## Final Submission Notes
- The final report is available in DOCX format only.
- `results/Multimodal_Emotion_Recognition_Report.docx` is the main submission artifact.
- The frontend source code is in `frontend/`; `node_modules/` and `dist/` are excluded from the repository.
- The backend and frontend run independently and are both verified.

## Clean Project Status
The repository is prepared for final submission with unnecessary build artifacts removed from the tracked files.

## Key Files for Review
- `README.md`
- `results/Multimodal_Emotion_Recognition_Report.docx`
- `app.py`
- `generate_report.py`
- `frontend/src/`


