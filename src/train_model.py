import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
import joblib

RAW_DIR = "data/raw"
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, "gesture_model.pkl")

def load_dataset():
    files = [f for f in os.listdir(RAW_DIR) if f.endswith(".csv")]
    if len(files) == 0:
        raise Exception("No dataset found. Run capture_dataset.py first.")

    rows = []
    for f in files:
        df = pd.read_csv(os.path.join(RAW_DIR, f))
        rows.append(df)

    data = pd.concat(rows, ignore_index=True)
    return data

def main():
    data = load_dataset()

    X = data.drop(columns=["label"]).values.astype(np.float32)
    y = data["label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=2000))
    ])

    print("\nTraining model: ")
    model.fit(X_train, y_train)

    print("\nTesting model: ")
    y_pred = model.predict(X_test)

    print("\nClassification Report: ")
    print(classification_report(y_test, y_pred))

    print("\nConfusion Matrix: ")
    print(confusion_matrix(y_test, y_pred))

    joblib.dump(model, MODEL_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")

if __name__ == "__main__":
    main()
