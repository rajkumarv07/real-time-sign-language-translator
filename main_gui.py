import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import threading
import run_gesture_to_voice
import voice_recognition
import os

class SignLanguageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sign Language Translator")
        self.root.geometry("700x550")
        self.stop_flag = threading.Event()
        self.thread = None

        self.title = tk.Label(root, text="Sign Language Translator", font=("Helvetica", 20, "bold"))
        self.title.pack(pady=10)

        self.status_label = tk.Label(root, text="Status: Idle", font=("Helvetica", 14))
        self.status_label.pack(pady=5)

        self.image_label = tk.Label(root)
        self.image_label.pack(pady=20)

        self.mode_frame = tk.Frame(root)
        self.mode_frame.pack(pady=10)

        self.gesture_btn = ttk.Button(self.mode_frame, text="Gesture to Voice", command=self.start_gesture_mode)
        self.gesture_btn.grid(row=0, column=0, padx=10)

        self.voice_btn = ttk.Button(self.mode_frame, text="Voice to Sign", command=self.start_voice_mode)
        self.voice_btn.grid(row=0, column=1, padx=10)

        self.stop_btn = ttk.Button(root, text="Stop", command=self.stop_mode)
        self.stop_btn.pack(pady=10)

        self.quit_btn = ttk.Button(root, text="Quit", command=self.quit_app)
        self.quit_btn.pack(pady=5)

    def update_status(self, msg):
        self.status_label.config(text=f"Status: {msg}")

    def update_image(self, img_path):
        try:
            if img_path and os.path.exists(img_path):
                img = Image.open(img_path).resize((250, 250))
                photo = ImageTk.PhotoImage(img)
                self.image_label.configure(image=photo)
                self.image_label.image = photo
        except Exception as e:
            self.update_status(f"Image Error: {e}")

    def stop_mode(self):
        if self.thread and self.thread.is_alive():
            self.stop_flag.set()
            self.thread.join(timeout=2)
        self.stop_flag.clear()
        self.update_status("Stopped")

    def start_gesture_mode(self):
        self.stop_mode()
        self.update_status("Starting Gesture to Voice")
        self.thread = threading.Thread(target=run_gesture_to_voice.run_gesture_to_voice,
                                       args=(self.update_status, self.update_image, self.stop_flag), daemon=True)
        self.thread.start()

    def start_voice_mode(self):
        self.stop_mode()
        self.update_status("Starting Voice to Sign")
        self.thread = threading.Thread(target=voice_recognition.run_voice_to_sign,
                                       args=(self.update_status, self.update_image, self.stop_flag), daemon=True)
        self.thread.start()

    def quit_app(self):
        self.stop_mode()
        self.root.destroy()  # Closes the GUI window cleanly

if __name__ == "__main__":
    root = tk.Tk()
    app = SignLanguageApp(root)
    root.mainloop()
