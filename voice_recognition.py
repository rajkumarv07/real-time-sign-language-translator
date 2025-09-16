import os
import queue
import time
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json
import pyttsx3
from difflib import SequenceMatcher

class VoiceRecognizer:
    def __init__(self):
        self.model = Model("model")
        self.recognizer = KaldiRecognizer(self.model, 16000)
        self.audio_queue = queue.Queue()
        self.tts_engine = pyttsx3.init()
        self.is_speaking = False  # Flag to check if TTS is speaking
        
        self.voice_map = {
            "hi": "images/hi.png",
            "hello": "images/hello.png",
            "good": "images/good.png",
            "bad": "images/bad.png",
            "shall we meet": "images/shall we meet.png",
            "ill come tomorrow": "images/ill come tomorrow.png",
            "eat": "images/eat.png",
            "peace or love": "images/peace or love.png",
            "super i agree": "images/super i agree.png",
            "lets solve this problem": "images/lets solve this problem.png",
            "ill take it as challenge": "images/ill take it as challenge.png",
            "lets work on it": "images/lets work on it.png",
            # Add all your voice commands here
        }
    
    def audio_callback(self, indata, frames, time_info, status):
        self.audio_queue.put(bytes(indata))
    
    def find_best_match(self, text):
        best_match = None
        highest_score = 0
        
        for phrase in self.voice_map.keys():
            similarity = SequenceMatcher(None, text.lower(), phrase).ratio()
            if similarity > highest_score and similarity > 0.6:
                highest_score = similarity
                best_match = phrase
                
        return best_match
    
    def run(self, update_status, update_image, stop_flag):
        update_status("Speak now...")
        
        with sd.RawInputStream(
            samplerate=16000,
            blocksize=8000,
            dtype='int16',
            channels=1,
            callback=self.audio_callback
        ):
            while not stop_flag.is_set():
                data = self.audio_queue.get()
                
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "")
                    
                    if text:
                        update_status(f"You said: {text}")
                        matched = self.find_best_match(text)
                        
                        if matched:
                            update_status(f"Matched: {matched}")
                            image_path = self.voice_map[matched]
                            if os.path.exists(image_path):
                                update_image(image_path)
                            else:
                                update_status(f"Image not found: {image_path}")
                            
                            if not self.is_speaking:  # Check if already speaking
                                self.is_speaking = True
                                try:
                                    self.tts_engine.say(matched)
                                    self.tts_engine.runAndWait()
                                except Exception as e:
                                    update_status(f"TTS Error: {e}")
                                finally:
                                    self.is_speaking = False
                        else:
                            update_status("No match found")
                            
                        time.sleep(1)

def run_voice_to_sign(update_status, update_image, stop_flag):
    recognizer = VoiceRecognizer()
    recognizer.run(update_status, update_image, stop_flag)
