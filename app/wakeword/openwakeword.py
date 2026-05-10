import numpy as np

class OpenWakeWordDetector(WakeWordDetector):

    def __init__(
        self,
        wakeword_models: list[str],
        threshold: float = 0.5,
    ):

        self.wakeword_models = wakeword_models
        self.threshold = threshold

        self.model = None
        self._is_running = False

        self.required_samples = 1280
        self.required_bytes = self.required_samples * 2

        self._audio_buffer = b""

    def start(self):

        self.model = Model(
            wakeword_models=self.wakeword_models
        )

        self._is_running = True

    def stop(self):

        self._is_running = False
        self.model = None
        self._audio_buffer = b""

    def process_frame(self, audio_frame: bytes):

        if not self._is_running:
            return None

        self._audio_buffer += audio_frame

        if len(self._audio_buffer) < self.required_bytes:
            return None

        chunk = self._audio_buffer[:self.required_bytes]
        self._audio_buffer = self._audio_buffer[self.required_bytes:]

        pcm = np.frombuffer(chunk, dtype=np.int16)
        audio = pcm.astype(np.float32) / 32768.0

        prediction = self.model.predict(audio)

        for keyword, score in prediction.items():

            if score >= self.threshold:
                return keyword

        return None