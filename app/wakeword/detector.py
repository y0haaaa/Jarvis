from abc import ABC, abstractmethod
from typing import Optional


class WakeWordDetector(ABC):
    @abstractmethod
    def start(self) -> None: pass

    @abstractmethod
    def stop(self) -> None: pass

    @abstractmethod
    def process_frame(self, audio_frame: bytes) -> Optional[str]: pass