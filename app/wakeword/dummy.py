from app.wakeword.detector import WakeWordDetector
from typing import Optional


class DummyWakeWord(WakeWordDetector):
    """Заглушка для тестирования - срабатывает каждые N фреймов"""

    def __init__(self, trigger_every: int = 100):
        self._is_running = False
        self._counter = 0
        self.trigger_every = trigger_every  # настраиваемый порог

    def start(self) -> None:
        self._is_running = True
        self._counter = 0  # сбрасываем при старте
        print(f"Dummy детектор запущен (сработает через {self.trigger_every} фреймов)")

    def stop(self) -> None:
        self._is_running = False
        print("Dummy детектор остановлен")

    def process_frame(self, audio_frame: bytes) -> Optional[str]:
        if not self._is_running:
            return None

        self._counter += 1

        if self._counter >= self.trigger_every:
            self._counter = 0  # сбрасываем для следующего цикла
            return "test_wake_word"

        return None