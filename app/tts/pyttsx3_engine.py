import pyttsx3
from app.tts.base import TTSBase


class PyTTSX3Engine(TTSBase):

    def __init__(self):

        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)

    def speak(self, text: str):

        print(f"🔊 [pyttsx3] {text}")

        self.engine.say(text)
        self.engine.runAndWait()