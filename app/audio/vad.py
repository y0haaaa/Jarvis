from typing import Optional, Callable
import numpy as np
import torch
from silero_vad import load_silero_vad, VADIterator


class SileroVoiceActivityDetector:
    def __init__(
        self,
        sample_rate: int = 16000,
        threshold: float = 0.65,
        min_silence_duration_ms: int = 700,
        speech_pad_ms: int = 100,
    ):
        self.sample_rate = sample_rate
        self.model = load_silero_vad()
        self.iterator = VADIterator(
            self.model,
            threshold=threshold,
            min_silence_duration_ms=min_silence_duration_ms,
            speech_pad_ms=speech_pad_ms,
            sampling_rate=sample_rate,
        )

        self.is_speaking = False
        self.frame_duration_ms = 30
        self.silence_timeout_ms = min_silence_duration_ms

    def reset(self):
        self.iterator.triggered = False
        self.iterator.temp_end = 0
        self.iterator.current_sample = 0

    def process_frame(self, audio_frame: bytes, callback: Optional[Callable] = None):
        if not audio_frame or len(audio_frame) == 0:
            return None

        pcm = np.frombuffer(audio_frame, dtype=np.int16).astype(np.float32) / 32768.0
        tensor = torch.from_numpy(pcm)

        event = self.iterator(tensor)
        if event is None:
            return None

        if "start" in event and not self.is_speaking:
            self.is_speaking = True
            if callback:
                callback("speech_start")

        if "end" in event and self.is_speaking:
            self.is_speaking = False
            if callback:
                callback("speech_end")

        return event