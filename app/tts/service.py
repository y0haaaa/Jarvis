import random
import threading
import queue
import tomllib
from pathlib import Path
from app.tts.edge_engine import EdgeTTSEngine
from app.tts.wav_engine import WavEngine

class TTSService:
    def __init__(self, voice_dir: str, lang: str = "ru"):
        """
        voice_dir = "Jarvis/sound/jarvis-og"
        lang      = "ru"  (папка со звуками и язык в voice.toml)
        """
        self.voice_dir = Path(voice_dir)
        self.lang = lang

        # 1. Загружаем voice.toml
        toml_path = self.voice_dir / "voice.toml"
        if not toml_path.exists():
            raise FileNotFoundError(f"Не найден {toml_path}")
        with open(toml_path, "rb") as f:
            config = tomllib.load(f)
        # Берём секцию reactions.ru (или что передано в lang)
        self.mapping = config["reactions"].get(self.lang, {})

        # 2. Папка со звуками: voice_dir/ru/
        sounds_path = self.voice_dir / self.lang
        if not sounds_path.exists():
            raise FileNotFoundError(f"Нет папки со звуками: {sounds_path}")

        # 3. Движки
        self.edge = EdgeTTSEngine()          # ваш класс
        self.wav = WavEngine(sounds_path)

        # 4. Очередь и поток
        self.queue = queue.Queue()
        self.running = True
        self.current_proc = None
        threading.Thread(target=self._worker, daemon=True).start()

    # --- публичные методы под ваши реакции ---
    def greet(self):           self._play_random("greet")
    def on_wake_word(self):    self._play_random("reply")
    def on_ok(self):           self._play_random("ok")
    def not_found(self):       self._play_random("not_found")
    def thanks(self):          self._play_random("thanks")
    def error(self):           self._play_random("error")
    def goodbye(self):         self._play_random("goodbye")

    def say(self, text: str):
        """Произвольная фраза через Edge TTS"""
        self._add_task(("edge", text))

    # --- внутренние методы ---
    def _play_random(self, category: str):
        sounds = self.mapping.get(category, [])
        if sounds:
            self._add_task(("wav", random.choice(sounds)))

    def _add_task(self, task):
        # очищаем очередь перед новой задачей (перебиваем)
        with self.queue.mutex:
            self.queue.queue.clear()
        self.queue.put(task)

    def _worker(self):
        while self.running:
            typ, data = self.queue.get()
            # останавливаем текущее воспроизведение
            if self.current_proc and self.current_proc.poll() is None:
                self.current_proc.terminate()
                import time
                time.sleep(0.1)

            if typ == "wav":
                self.current_proc = self.wav.play(data)
            else:  # edge
                self.current_proc = self.edge.speak(data)

    def stop(self):
        self.running = False
        if self.current_proc and self.current_proc.poll() is None:
            self.current_proc.terminate()