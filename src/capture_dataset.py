import cv2
import mediapipe as mp
import numpy as np
import pandas as pd
import os
from datetime import datetime

from utils import landmarks_to_features

DATA_DIR = "data/raw"
os.makedirs(DATA_DIR, exist_ok=True)

GESTURE_KEYS = {
    "1": "one",
    "2": "two",
    "3": "hand"
}

def save_sample(features, label):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{label}_{timestamp}.csv"
    path = os.path.join(DATA_DIR, filename)

    df = pd.DataFrame([features])
    df["label"] = label
    df.to_csv(path, index=False)

def main():
    cap = cv2.VideoCapture(0)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    )

    current_label = None
    sample_count = 0

    print("\n--- DATASET CAPTURE MODE ---")
    print("Press 1 for ONE finger gesture")
    print("Press 2 for TWO fingers gesture")
    print("Press 3 for OPEN HAND gesture")
    print("Press 0 to stop recording")
    print("Press q to quit\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            if current_label is not None:
                features = landmarks_to_features(hand_landmarks)
                save_sample(features, current_label)
                sample_count += 1

                cv2.putText(
                    frame,
                    f"Recording: {current_label} ({sample_count})",
                    (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )
            else:
                cv2.putText(
                    frame,
                    "Not Recording (press 1/2/3 to start)",
                    (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 255, 255),
                    2
                )

        else:
            cv2.putText(
                frame,
                "No hand detected",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        cv2.putText(
            frame,
            "Keys: 1=one | 2=two | 3=hand | 0=stop | q=quit",
            (10, 450),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (200, 200, 200),
            2
        )

        cv2.imshow("Capture Dataset", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        elif key == ord("0"):
            current_label = None
            print("Stopped recording.")

        elif chr(key) in GESTURE_KEYS:
            current_label = GESTURE_KEYS[chr(key)]
            sample_count = 0
            print(f"Recording started for: {current_label}")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
