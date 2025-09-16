import cv2
import mediapipe as mp
import numpy as np
import joblib
import pyttsx3
from collections import deque, Counter
import time  # Import the time module

class GestureRecognizer:
    def __init__(self):
        self.model = joblib.load("gesture_model.pkl")
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.gesture_buffer = deque(maxlen=15)
        self.last_gesture = None
        self.last_spoken_time = 0
        
        # Gesture mapping
        self.gesture_map = {
            "hi": "images/hi.png",
             "hello": "images/hello.png",
             "good":"images/good.png",
             "bad":"images/bad.png",
             "shall we meet":"images/shall we meet.png",
             "ill come tomorrow":"images/ill come tomorrow",
             "eat":"images/eat.png",
             "peace or love":"images/peace or love.png",
             "super i agree":"images/super i agree.png",
             "lets solve this problem":"images/lets solve this problem.png",
             "ill take it as challenge":"images/ill take it as challenge",
             "lets work on it":"images/lets work on it",
            # Add all your gestures here
        }
        
        # Initialize TTS engine
        self.tts_engine = pyttsx3.init()
        
    def normalize_landmarks(self, landmarks):
        base = landmarks[0]
        normalized = []
        for lm in landmarks:
            normalized.extend([lm.x - base.x, lm.y - base.y, lm.z - base.z])
        
        max_val = max(abs(x) for x in normalized) + 1e-6
        return [x/max_val for x in normalized]
    
    def process_frame(self, frame):
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            landmarks = results.multi_hand_landmarks[0].landmark
            features = self.normalize_landmarks(landmarks)
            
            try:
                prediction = self.model.predict([features])[0]
                self.gesture_buffer.append(prediction)
            except Exception as e:
                print(f"Prediction error: {e}")
                return frame, None
                
            # Draw landmarks
            mp.solutions.drawing_utils.draw_landmarks(
                frame, results.multi_hand_landmarks[0],
                self.mp_hands.HAND_CONNECTIONS)
            
        else:
            self.gesture_buffer.append(None)
            
        return frame, self._get_confident_gesture()
    
    def _get_confident_gesture(self):
        valid_gestures = [g for g in self.gesture_buffer if g is not None]
        if not valid_gestures:
            return None
            
        most_common, count = Counter(valid_gestures).most_common(1)[0]
        
        # Only return gesture if it appears consistently
        if count >= 12 and most_common != self.last_gesture:
            self.last_gesture = most_common
            return most_common
        return None
    
    def speak_gesture(self, gesture):
        current_time = time.time()  # This line now works because time is imported
        if current_time - self.last_spoken_time > 1.5:  # Throttle speech
            self.tts_engine.say(gesture)
            self.tts_engine.runAndWait()
            self.last_spoken_time = current_time
            return self.gesture_map.get(gesture)
        return None

def run_gesture_to_voice(update_status, update_image, stop_flag):
    recognizer = GestureRecognizer()
    cap = cv2.VideoCapture(0)
    
    while not stop_flag.is_set():
        ret, frame = cap.read()
        if not ret:
            continue
            
        frame, gesture = recognizer.process_frame(frame)
        
        if gesture:
            update_status(f"Detected: {gesture}")
            image_path = recognizer.speak_gesture(gesture)
            if image_path:
                update_image(image_path)
        
        cv2.imshow("Gesture Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()
