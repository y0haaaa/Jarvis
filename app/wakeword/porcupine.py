from app.wakeword.detector import WakeWordDetector
from typing import Optional
import pvporcupine
import struct


class PorcupineWakeWord(WakeWordDetector):
    """Реальный детектор через Porcupine"""

    def __init__(self,
                 access_key: str,
                 keywords: list = ["jarvis", "computer"],
                 sensitivities: list = None):

        self.access_key = access_key
        self.keywords = keywords
        self.sensitivities = sensitivities or [0.5] * len(keywords)
        self.porcupine = None
        self._is_running = False

    def start(self) -> None:
        """Инициализация Porcupine"""
        self.porcupine = pvporcupine.create(
            access_key=self.access_key,
            keywords=self.keywords,
            sensitivities=self.sensitivities
        )
        self._is_running = True
        print(f"Porcupine запущен. Слушаю: {self.keywords}")

    def stop(self) -> None:
        """Остановка и очистка"""
        self._is_running = False
        if self.porcupine:
            self.porcupine.delete()
            self.porcupine = None

    def process_frame(self, audio_frame: bytes) -> Optional[str]:
        if not self._is_running or not self.porcupine:
            return None

        frame_length = self.porcupine.frame_length
        expected_bytes = frame_length * 2

        if len(audio_frame) != expected_bytes:
            # Пропускаем фрейм неправильного размера
            return None

        pcm = struct.unpack_from("h" * frame_length, audio_frame)
        keyword_index = self.porcupine.process(pcm)

        if keyword_index >= 0:
            return self.keywords[keyword_index]
        return None

    @property
    def frame_length(self) -> int:
        """Сколько сэмплов нужно передавать за раз"""
        return self.porcupine.frame_length if self.porcupine else 512