import pyaudio


class AudioRecorder:
    def __init__(self, sample_rate: int = 16000, frame_size: int = 512, channels: int = 1):
        self.sample_rate = sample_rate
        self.frame_size = frame_size
        self.channels = channels
        self._running = False
        self._callback = None
        self._audio = pyaudio.PyAudio()
        self._stream = None

    def start(self, callback):
        self._callback = callback
        self._running = True

        self._stream = self._audio.open(
            format=pyaudio.paInt16,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.frame_size,
            stream_callback=self._stream_callback,
        )

        self._stream.start_stream()
        print(f"AudioRecorder started @ {self.sample_rate}Hz, {self.frame_size} frames")

    def stop(self):
        self._running = False
        if self._stream:
            self._stream.stop_stream()
            self._stream.close()
            self._stream = None
        self._callback = None
        print("AudioRecorder stopped")

    def _stream_callback(self, in_data, frame_count, time_info, status):
        if not self._running:
            return (None, pyaudio.paAbort)

        if self._callback:
            self._callback(in_data)

        return (None, pyaudio.paContinue)

    def is_running(self):
        return self._running and self._stream is not None and self._stream.is_active()