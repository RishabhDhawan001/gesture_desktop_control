import cv2
import time
import numpy as np
import mediapipe as mp
import joblib
import os
from utils import landmarks_to_features
from storage import get_mapping, get_settings
from actions import ACTIONS
from trainer import MODEL_PATH

class GestureService:
    def __init__(self):
        self.running = False
        self.paused = False
        self.last_action_time = 0.0

    def load_model(self):
        if not os.path.exists(MODEL_PATH):
            return None
        return joblib.load(MODEL_PATH)

    def start_loop(self, emit_event):
        model = self.load_model()
        cap = cv2.VideoCapture(0)
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )
        self.running = True
        emit_event({"type": "status", "running": True, "paused": self.paused})
        while self.running:
            settings = get_settings()
            mapping = get_mapping()
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)
            if model is None:
                emit_event({"type": "error", "message": "No model found. Train first."})
                time.sleep(1.0)
                model = self.load_model()
                continue
            if results.multi_hand_landmarks:
                hl = results.multi_hand_landmarks[0]
                feats = landmarks_to_features(hl).reshape(1, -1)
                probs = model.predict_proba(feats)[0]
                classes = model.classes_
                best_idx = int(np.argmax(probs))
                gesture = str(classes[best_idx])
                confidence = float(probs[best_idx])
                emit_event({"type": "prediction", "gesture": gesture, "confidence": confidence})
                now = time.time()
                conf_th = float(settings.get("confidence_threshold", 0.85))
                cooldown = float(settings.get("cooldown_seconds", 1.0))
                if (not self.paused
                    and confidence >= conf_th
                    and (now - self.last_action_time) >= cooldown):
                    if gesture in mapping:
                        action_name = mapping[gesture].get("action")
                        if action_name in ACTIONS:
                            ACTIONS[action_name]()
                            self.last_action_time = now
                            emit_event({"type": "action", "gesture": gesture, "action": action_name})
            else:
                emit_event({"type": "prediction", "gesture": None, "confidence": 0.0})
            time.sleep(0.03)
        cap.release()
        emit_event({"type": "status", "running": False, "paused": self.paused})

    def stop(self):
        self.running = False

    def toggle_pause(self):
        self.paused = not self.paused
        return self.paused
