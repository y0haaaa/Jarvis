import subprocess
from pathlib import Path

class WavEngine:
    def __init__(self, sounds_dir: Path):
        self.sounds_dir = sounds_dir

    def play(self, name: str):
        # ищем в папке sounds_dir файл name.wav
        path = self.sounds_dir / f"{name}.wav"
        if not path.exists():
            print(f"Файл не найден: {path}")
            return None
        print(f"🔊 [Jarvis Sound] {name}")
        return subprocess.Popen(["afplay", str(path)])