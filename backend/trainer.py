import os
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from storage import DATA_RAW, MODELS_DIR, ensure_dirs

MODEL_PATH = os.path.join(MODELS_DIR, "gesture_model.pkl")

def load_dataset():
    ensure_dirs()
    files = [f for f in os.listdir(DATA_RAW) if f.endswith(".csv")]
    if len(files) == 0:
        raise Exception("No dataset found in backend/data/raw")
    rows = []
    for f in files:
        rows.append(pd.read_csv(os.path.join(DATA_RAW, f)))
    return pd.concat(rows, ignore_index=True)

def train_model():
    data = load_dataset()
    X = data.drop(columns=["label"]).values.astype(np.float32)
    y = data["label"].values
    if len(set(y)) < 2:
        raise Exception("Need at least 2 gesture classes to train")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=2000))
    ])
    model.fit(X_train, y_train)
    acc = float(model.score(X_test, y_test))
    joblib.dump(model, MODEL_PATH)
    return {
        "accuracy": acc,
        "model_path": MODEL_PATH,
        "classes": list(model.classes_),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test))
    }
