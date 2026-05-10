"""
Калибровка жестового управления.

Сохраняет профиль в ~/.jarvis_gesture_calibration.json
Параметры:
  - зона камеры (x0, y0, x1, y1)
  - smoothing (сглаживание курсора 0..1)
  - invert_x (зеркало по X)
  - sensitivity (множитель скорости скролла)
"""
import json
import time
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Optional

PROFILE_PATH = Path.home() / ".jarvis_gesture_calibration.json"


@dataclass
class GestureProfile:
    # Зона камеры которая маппится на весь экран
    cal_x0: float = 0.0
    cal_y0: float = 0.0
    cal_x1: float = 1.0
    cal_y1: float = 1.0
    # Управление
    smoothing:   float = 0.5    # EMA сглаживание (0 = мгновенно, 1 = не двигается)
    invert_x:    bool  = True   # зеркалить X (фронтальная камера)
    sensitivity: float = 1.0    # множитель скорости скролла
    drag_hold:   float = 0.5    # секунд удержания pinch для начала drag

    def save(self, path: Path = PROFILE_PATH):
        path.write_text(json.dumps(asdict(self), indent=2))
        print(f"💾 Профиль сохранён: {path}")

    @classmethod
    def load(cls, path: Path = PROFILE_PATH) -> "GestureProfile":
        if path.exists():
            data = json.loads(path.read_text())
            return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        return cls()


class GestureCalibrator:
    """
    Режим калибровки — собирает позиции руки и вычисляет профиль.

    Использование:
        cal = GestureCalibrator()
        cal.start()
        # ... в каждом кадре если есть рука:
        cal.feed(hand_x, hand_y)
        # ... через CAL_DURATION секунд:
        if cal.is_done():
            profile = cal.finish()
    """

    CAL_DURATION = 4.0  # секунд сбора позиций

    def __init__(self):
        self._samples: list[tuple[float, float]] = []
        self._start_time: Optional[float] = None
        self.active = False

    def start(self):
        self._samples    = []
        self._start_time = time.time()
        self.active      = True
        print("📐 Калибровка начата — двигай указательным пальцем по всей рабочей зоне...")

    def feed(self, x: float, y: float):
        if self.active:
            self._samples.append((x, y))

    def remaining(self) -> float:
        if not self._start_time:
            return 0.0
        return max(0.0, self.CAL_DURATION - (time.time() - self._start_time))

    def is_done(self) -> bool:
        return self.active and self.remaining() == 0.0

    def finish(self, base: Optional[GestureProfile] = None) -> GestureProfile:
        """Вычисляет зону и возвращает обновлённый профиль."""
        self.active = False
        profile = base or GestureProfile.load()

        if len(self._samples) < 5:
            print("⚠️  Мало данных для калибровки.")
            return profile

        xs = [s[0] for s in self._samples]
        ys = [s[1] for s in self._samples]

        pad_x = (max(xs) - min(xs)) * 0.08
        pad_y = (max(ys) - min(ys)) * 0.08

        profile.cal_x0 = max(0.0, min(xs) - pad_x)
        profile.cal_y0 = max(0.0, min(ys) - pad_y)
        profile.cal_x1 = min(1.0, max(xs) + pad_x)
        profile.cal_y1 = min(1.0, max(ys) + pad_y)

        profile.save()
        print(f"✅ Зона: x=[{profile.cal_x0:.2f}..{profile.cal_x1:.2f}]  "
              f"y=[{profile.cal_y0:.2f}..{profile.cal_y1:.2f}]  "
              f"({len(self._samples)} сэмплов)")
        return profile
