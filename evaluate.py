"""Reproducible word-group holdout for the existing processed TESS dataset."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, LabelEncoder

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/processed"
ARTIFACT = ROOT / "models/runtime/demo_models.joblib"
MFCC_COLUMNS = [f"mfcc_{i}" for i in range(13)]
SEED = 42


def load_data(directory=DATA):
    directory = Path(directory)
    x = np.load(directory / "X_speech.npy", allow_pickle=False)
    y = np.load(directory / "y_speech.npy", allow_pickle=False)
    tokens = pd.read_csv(directory / "text_dataset.csv")
    text = np.load(directory / "X_text.npy", allow_pickle=False)
    encoded_y = np.load(directory / "y_text.npy", allow_pickle=False)
    fusion = np.load(directory / "X_fusion.npy", allow_pickle=False)
    fusion_y = np.load(directory / "y_fusion.npy", allow_pickle=False)
    if tokens.isna().any().any() or x.shape != (len(tokens), 13) or not np.isfinite(x).all():
        raise ValueError("Invalid processed features")
    vocab = {word: i + 1 for i, word in enumerate(dict.fromkeys(tokens["text"]))}
    if not (np.array_equal(y, tokens["emotion"].to_numpy())
            and np.array_equal(y, fusion_y)
            and np.array_equal(text.ravel(), tokens["text"].map(vocab).to_numpy())
            and np.array_equal(encoded_y, LabelEncoder().fit_transform(y))
            and np.array_equal(fusion, np.concatenate([x, text], axis=1))):
        raise ValueError("Processed feature/label alignment mismatch")
    frame = pd.DataFrame(x, columns=MFCC_COLUMNS)
    frame["word"] = tokens["text"]
    return frame, y


def split_by_word(frame, labels):
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
                       .split(frame, labels, groups=frame["word"]))
    if not set(frame.iloc[train].word).isdisjoint(frame.iloc[test].word):
        raise ValueError("Word group leakage")
    if set(labels[train]) != set(labels[test]):
        raise ValueError("All classes must occur in both partitions")
    return train, test


def train_and_evaluate(directory=DATA):
    frame, y = load_data(directory)
    train, test = split_by_word(frame, y)
    x_train, x_test = frame.iloc[train], frame.iloc[test]
    labels = sorted(set(y))
    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(x_train[MFCC_COLUMNS], y[train])
    speech = RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)
    speech.fit(x_train[MFCC_COLUMNS], y[train])
    fusion = Pipeline([
        ("features", ColumnTransformer([
            ("token", OneHotEncoder(handle_unknown="ignore"), ["word"]),
            ("mfcc", "passthrough", MFCC_COLUMNS),
        ])),
        ("model", RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)),
    ])
    fusion.fit(x_train, y[train])

    def report(pred):
        return {"accuracy": round(float(accuracy_score(y[test], pred)), 4),
                "balanced_accuracy": round(float(balanced_accuracy_score(y[test], pred)), 4),
                "macro_f1": round(float(f1_score(y[test], pred, labels=labels, average="macro", zero_division=0)), 4)}

    count_table = pd.crosstab(frame["word"], y)
    equally_represented = bool((count_table == count_table.iloc[:, [0]].to_numpy()).all().all())
    result = {
        "samples": len(frame), "unique_words": int(frame.word.nunique()),
        "classes": labels, "every_word_equally_represented_in_all_classes": equally_represented,
        "split": "GroupShuffleSplit by word, seed 42, 20% of unique words held out",
        "train_rows": len(train), "test_rows": len(test),
        "train_words": int(x_train.word.nunique()), "test_words": int(x_test.word.nunique()),
        "metrics": {"majority_baseline": report(baseline.predict(x_test[MFCC_COLUMNS])),
                    "speech": report(speech.predict(x_test[MFCC_COLUMNS])),
                    "fusion": report(fusion.predict(x_test))},
        "limitations": ["Processed row alignment checked but original speaker/file manifest is absent.",
                        "Words are filename tokens, not sentiment-bearing transcripts.",
                        "Word holdout is not a speaker-disjoint or real-world evaluation.",
                        "All held-out words are unseen by the fusion encoder; unknown tokens are ignored."],
    }
    prior = {label: float(np.mean(y[train] == label)) for label in labels}
    bundle = {"speech": speech, "fusion": fusion, "prior": prior,
              "vocabulary": set(x_train.word), "classes": labels}
    return result, bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/word_holdout.json")
    parser.add_argument("--artifact", type=Path, default=ARTIFACT)
    args = parser.parse_args()
    result, bundle = train_and_evaluate()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.artifact.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    joblib.dump(bundle, args.artifact, compress=3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
