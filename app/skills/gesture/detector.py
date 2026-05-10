"""
Распознавание жестов через MediaPipe Tasks API (mediapipe >= 0.10).

Жесты:
  pinch       — большой и указательный сведены
  fist        — кулак (0 пальцев вверх)
  open_palm   — ладонь (5 пальцев вверх)
  point       — только указательный вверх
  two_fingers — указательный + средний вверх
  grab        — полузакрытая ладонь (пальцы выше MCP, но ниже PIP)
  unknown     — всё остальное
"""
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from .camera import CameraManager

MODEL_URL  = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_PATH = Path(__file__).parent / "hand_landmarker.task"


def _ensure_model():
    if not MODEL_PATH.exists():
        print("📥 Скачиваю модель hand_landmarker.task...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("✅ Модель загружена.")


@dataclass
class HandState:
    gesture: str
    x: float   # нормализованные координаты указательного пальца (0..1)
    y: float


class GestureDetector:
    TIPS = [4, 8, 12, 16, 20]   # кончики пальцев
    PIPS = [3, 6, 10, 14, 18]   # суставы PIP (второй сустав)
    MCPS = [2, 5,  9, 13, 17]   # суставы MCP (основание пальца)

    # Точка трекинга: landmark 9 — MCP среднего пальца.
    # Почти не двигается при сгибании пальцев → нет прыжка курсора
    # при переходе point → fist.
    TRACK_LM = 9

    # Дебаунс: жест засчитывается только после N одинаковых кадров подряд
    DEBOUNCE_FRAMES = 4

    def __init__(self, camera_index: Optional[int] = None):
        _ensure_model()

        options = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )
        self._landmarker = mp_vision.HandLandmarker.create_from_options(options)
        self.camera = CameraManager(camera_index)
        self._start_ms = int(time.time() * 1000)

        # История для дебаунса
        self._gesture_history: list[str] = []

    def _fingers_up(self, lm) -> list[bool]:
        """Строгий тест: кончик выше PIP-сустава."""
        up = [lm[4].x < lm[3].x]   # большой палец
        for tip, pip in zip(self.TIPS[1:], self.PIPS[1:]):
            up.append(lm[tip].y < lm[pip].y)
        return up

    def _fingers_up_loose(self, lm) -> list[bool]:
        """Мягкий тест: кончик выше MCP-сустава (основания пальца).
        Срабатывает при полузакрытой ладони."""
        up = [lm[4].x < lm[3].x]   # большой палец
        for tip, mcp in zip(self.TIPS[1:], self.MCPS[1:]):
            up.append(lm[tip].y < lm[mcp].y)
        return up

    def _classify(self, lm) -> str:
        # Pinch: большой и указательный сведены
        pinch = ((lm[4].x - lm[8].x) ** 2 + (lm[4].y - lm[8].y) ** 2) ** 0.5
        if pinch < 0.05:
            return "pinch"

        f       = self._fingers_up(lm)        # строгий
        f_loose = self._fingers_up_loose(lm)  # мягкий
        count       = sum(f)
        count_loose = sum(f_loose)

        if count == 0 and count_loose <= 1: return "fist"
        if count == 5:                      return "open_palm"
        if f[1] and not any(f[2:]):         return "point"
        if f[1] and f[2] and not f[3] and not f[4]: return "two_fingers"

        # Полузакрытая ладонь: 3+ пальца выше MCP, но не все выше PIP
        if count_loose >= 3 and count < 4:  return "grab"

        return "unknown"

    def _classify_stable(self, lm) -> str:
        """Дебаунс: возвращает жест только если он стабилен N кадров подряд."""
        raw = self._classify(lm)
        self._gesture_history.append(raw)
        if len(self._gesture_history) > self.DEBOUNCE_FRAMES:
            self._gesture_history.pop(0)
        # Большинство голосов за последние N кадров
        return max(set(self._gesture_history), key=self._gesture_history.count)

    def read(self) -> Optional[HandState]:
        ok, frame = self.camera.read()
        if not ok:
            return None
        ts_ms = int(time.time() * 1000) - self._start_ms
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self._landmarker.detect_for_video(mp_image, ts_ms)
        if not result.hand_landmarks:
            self._gesture_history.clear()
            return None
        lm = result.hand_landmarks[0]
        track = lm[self.TRACK_LM]
        return HandState(gesture=self._classify_stable(lm), x=track.x, y=track.y)

    def close(self):
        self.camera.close()
        self._landmarker.close()
