import numpy as np
def landmarks_to_features(hand_landmarks):
    coords = []
    for lm in hand_landmarks.landmark:
        coords.append([lm.x, lm.y, lm.z])

    coords = np.array(coords, dtype=np.float32)

    wrist = coords[0].copy()
    coords = coords - wrist

    max_dist = np.max(np.linalg.norm(coords[:, :2], axis=1))
    if max_dist > 0:
        coords[:, :2] /= max_dist

    return coords.flatten()
