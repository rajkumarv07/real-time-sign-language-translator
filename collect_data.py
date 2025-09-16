import cv2
import mediapipe as mp
import os
import numpy as np
from datetime import datetime

# Configuration
GESTURE_LABEL = "eyes"  # Change this for each new gesture
SAMPLES_PER_GESTURE = 200  # Number of samples to collect
DATA_DIR = "gesture_data"

# Create directory for gesture
gesture_dir = os.path.join(DATA_DIR, GESTURE_LABEL.replace(" ", "_"))
os.makedirs(gesture_dir, exist_ok=True)

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Normalization function
def normalize_landmarks(landmarks):
    base = landmarks[0]
    normalized = []
    for lm in landmarks:
        normalized.extend([lm.x - base.x, lm.y - base.y, lm.z - base.z])
    
    max_val = max(abs(x) for x in normalized) + 1e-6
    return [x/max_val for x in normalized]

# Main collection loop
cap = cv2.VideoCapture(0)
count = 0

while count < SAMPLES_PER_GESTURE:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw landmarks
            mp.solutions.drawing_utils.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # Save normalized landmarks
            norm_landmarks = normalize_landmarks(hand_landmarks.landmark)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            np.save(os.path.join(gesture_dir, f"{timestamp}.npy"), norm_landmarks)
            count += 1

    # Display status
    cv2.putText(frame, f"Collecting: {GESTURE_LABEL}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, f"Samples: {count}/{SAMPLES_PER_GESTURE}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Data Collection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"Collected {count} samples for {GESTURE_LABEL}")
