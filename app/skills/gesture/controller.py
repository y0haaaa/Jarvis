"""
Высокоуровневый контроллер жестового управления.
Запускает/останавливает gesture loop в фоновом потоке.
Используется из Assistant по голосовой команде.
"""
import threading
import time

import cv2
import mediapipe as mp

from .detector import GestureDetector, _ensure_model
from .executor import GestureExecutor


class GestureController:

    def __init__(self, camera_index: int = 1):
        self._camera_index = camera_index
        self._active = False
        self._thread: threading.Thread | None = None

    @property
    def active(self) -> bool:
        return self._active

    def start(self):
        if self._active:
            print("🖐  Жесты уже активны")
            return
        _ensure_model()
        self._active = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print("🖐  Жестовое управление включено")

    def stop(self):
        if not self._active:
            return
        self._active = False
        print("🖐  Жестовое управление выключено")

    def _loop(self):
        detector = GestureDetector(camera_index=self._camera_index)
        executor = GestureExecutor()
        prev_gesture = "—"

        try:
            while self._active:
                ok, frame = detector.camera.read()
                if not ok:
                    break

                ts_ms = int(time.time() * 1000) - detector._start_ms
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = detector._landmarker.detect_for_video(
                    mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts_ms
                )

                gesture = "—"
                hand_x, hand_y = 0.5, 0.5

                if result.hand_landmarks:
                    lm = result.hand_landmarks[0]
                    gesture = detector._classify(lm)
                    hand_x, hand_y = lm[8].x, lm[8].y

                    if prev_gesture == "pinch" and gesture not in ("pinch", "fist"):
                        executor.handle_pinch_release()

                    executor.handle(gesture, hand_x, hand_y)

                prev_gesture = gesture

        finally:
            # Если вышли в середине drag — отпустить кнопку
            if executor._dragging:
                from pynput.mouse import Button, Controller as MouseController
                MouseController().release(Button.left)
            detector.close()
            print("🖐  Gesture loop завершён")
