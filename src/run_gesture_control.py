import cv2
import mediapipe as mp
import joblib
import time
import numpy as np

from utils import landmarks_to_features
from actions import ACTION_MAP

MODEL_PATH = "models/gesture_model.pkl"

CONFIDENCE_THRESHOLD = 0.85
COOLDOWN_SECONDS = 1.0

def main():
    model = joblib.load(MODEL_PATH)

    cap = cv2.VideoCapture(0)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    )

    last_action_time = 0
    last_gesture = None

    print("\n--- GESTURE CONTROL RUNNING ---")
    print("Press Q to quit.")
    print("Press P to pause/resume.\n")

    paused = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)

        gesture = None
        confidence = 0.0

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            features = landmarks_to_features(hand_landmarks).reshape(1, -1)

            probs = model.predict_proba(features)[0]
            classes = model.classes_

            best_idx = int(np.argmax(probs))
            gesture = classes[best_idx]
            confidence = float(probs[best_idx])

            # UI overlay
            cv2.putText(frame, f"Gesture: {gesture}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, f"Confidence: {confidence:.2f}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            # Trigger action
            now = time.time()
            if (not paused and confidence >= CONFIDENCE_THRESHOLD
                and (now - last_action_time) >= COOLDOWN_SECONDS):

                # Extra safety: don't repeat same gesture instantly
                if gesture != last_gesture:
                    if gesture in ACTION_MAP:
                        ACTION_MAP[gesture]()
                        last_action_time = now
                        last_gesture = gesture

        else:
            cv2.putText(frame, "No hand detected", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        if paused:
            cv2.putText(frame, "PAUSED", (10, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        cv2.putText(frame, "Q=Quit | P=Pause/Resume", (10, 450),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

        cv2.imshow("Gesture Desktop Control", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break
        elif key == ord("p"):
            paused = not paused

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
