import asyncio
import subprocess
import tempfile
from pathlib import Path
from typing import Optional
import edge_tts
from app.tts.base import TTSBase


class EdgeTTSEngine(TTSBase):

    def __init__(self, voice: str = "ru-RU-DmitryNeural"):
        self.voice = voice
        self.current_process: Optional[subprocess.Popen] = None
        self.temp_file: Optional[Path] = None

    def speak(self, text: str) -> subprocess.Popen:
        print(f"🔊 [edge-tts] {text}")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self.current_process = loop.run_until_complete(self._speak_async(text))
        loop.close()

        return self.current_process

    async def _speak_async(self, text: str) -> subprocess.Popen:
        # Создаем временный файл
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            temp_path = Path(tmp.name)

        # Генерируем речь
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(str(temp_path))

        # Воспроизводим
        process = subprocess.Popen(["afplay", str(temp_path)])

        # Очистка после воспроизведения
        def cleanup():
            try:
                temp_path.unlink()
            except:
                pass

        # Запускаем очистку в отдельном потоке
        import threading
        threading.Timer(process.wait() if process.poll() is None else 0, cleanup).start()

        return process

    def stop(self):
        if self.current_process and self.current_process.poll() is None:
            self.current_process.terminate()
            self.current_process = None