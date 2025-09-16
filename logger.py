# logger.py
import os
from datetime import datetime
from pymongo import MongoClient

# MongoDB setup (optional)
try:
    mongo = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = mongo["sign_language_logs"]
    gesture_col = db["gesture_logs"]
except:
    mongo = None

def log_event(event_type, message):
    if mongo:
        try:
            gesture_col.insert_one({
                "timestamp": datetime.now(),
                "type": event_type,
                "message": message
            })
        except:
            pass  # Silent fail

def log_to_file(event_type, message):
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    log_path = os.path.join(desktop, "gesture_logs.txt")
    with open(log_path, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {event_type.upper()}: {message}\n")
