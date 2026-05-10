from collections import deque


class PreRollBuffer:
    def __init__(self, max_frames: int = 10):
        self.buffer = deque(maxlen=max_frames)

    def append(self, frame: bytes):
        self.buffer.append(frame)

    def clear(self):
        self.buffer.clear()

    def to_list(self):
        return list(self.buffer)