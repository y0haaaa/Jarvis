from collections import deque


class VoiceSession:
    def __init__(self, pre_roll_size: int = 10):
        self.pre_roll = deque(maxlen=pre_roll_size)
        self.command_frames = []
        self.speech_started = False
        self.silence_ms = 0

    def reset(self):
        self.pre_roll.clear()
        self.command_frames.clear()
        self.speech_started = False
        self.silence_ms = 0

    def append_command_frame(self, audio_frame: bytes):
        self.command_frames.append(audio_frame)

    def get_audio(self) -> bytes:
        return b"".join(self.command_frames)

    def prime_from_preroll(self):
        self.command_frames = list(self.pre_roll)