import torch
import numpy as np
import whisper


class WhisperSTTEngine:

    def __init__(self, model: str = "base"):
        print(f"Загрузка Whisper модели...{model}")
        self.model = whisper.load_model(model)
        print("Whisper модель загружена")

    def transcribe(self, audio_bytes: bytes) -> str:
        pcm = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        audio = torch.from_numpy(pcm).float()
        result = self.model.transcribe(
            audio.numpy(),
            language="ru",
            fp16=False
        )

        return result["text"].strip()