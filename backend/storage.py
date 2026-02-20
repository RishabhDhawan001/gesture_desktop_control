import os
import json
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_RAW = os.path.join(DATA_DIR, "raw")
DATA_PROCESSED = os.path.join(DATA_DIR, "processed")

MODELS_DIR = os.path.join(BASE_DIR, "models")
CONFIG_DIR = os.path.join(BASE_DIR, "config")

MAPPING_PATH = os.path.join(CONFIG_DIR, "mapping.json")
SETTINGS_PATH = os.path.join(CONFIG_DIR, "settings.json")

def ensure_dirs():
    os.makedirs(DATA_RAW, exist_ok=True)
    os.makedirs(DATA_PROCESSED, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(CONFIG_DIR, exist_ok=True)
    if not os.path.exists(MAPPING_PATH):
        default_mapping={
            "one": {"action": "TAB_NEXT"},
            "two": {"action": "TAB_PREV"},
            "hand": {"action": "MEDIA_PLAY_PAUSE"}
        }
        with open(MAPPING_PATH, "w") as f:
            json.dump(default_mapping, f, indent=2)
    if not os.path.exists(SETTINGS_PATH):
        with open(SETTINGS_PATH, "w") as f:
            json.dump({"confidence_threshold": 0.85, "cooldown_seconds": 1.0}, f, indent=2)

def list_gestures():
    ensure_dirs()
    labels = set()
    for f in os.listdir(DATA_RAW):
        if f.endswith(".csv"):
            labels.add(f.split("_")[0])
    return sorted(list(labels))

def save_sample(features, label):
    ensure_dirs()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = os.path.join(DATA_RAW, f"{label}_{ts}.csv")
    df = pd.DataFrame([features])
    df["label"] = label
    df.to_csv(path, index=False)

def delete_gesture(label):
    ensure_dirs()
    for f in os.listdir(DATA_RAW):
        if f.startswith(label + "_") and f.endswith(".csv"):
            os.remove(os.path.join(DATA_RAW, f))
    mapping = get_mapping()
    if label in mapping:
        del mapping[label]
        save_mapping(mapping)

def get_mapping():
    ensure_dirs()
    with open(MAPPING_PATH, "r") as f:
        return json.load(f)

def save_mapping(mapping):
    ensure_dirs()
    with open(MAPPING_PATH, "w") as f:
        json.dump(mapping, f, indent=2)

def get_settings():
    ensure_dirs()
    with open(SETTINGS_PATH, "r") as f:
        return json.load(f)

def save_settings(settings):
    ensure_dirs()
    with open(SETTINGS_PATH, "w") as f:
        json.dump(settings, f, indent=2)
