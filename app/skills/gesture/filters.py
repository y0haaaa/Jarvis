"""
One Euro Filter — адаптивный фильтр для сглаживания движений курсора.

Преимущество перед EMA:
  - Медленное движение (дрожание руки) → сильная фильтрация
  - Быстрое движение → минимальная фильтрация, нет задержки

Параметры:
  min_cutoff: базовая частота среза (ниже = плавнее, но больше задержка)
  beta:       чувствительность к скорости (выше = быстрее отключает фильтр)
"""
import math
import time


class OneEuroFilter:

    def __init__(self, min_cutoff: float = 0.8, beta: float = 0.05, d_cutoff: float = 1.0):
        self.min_cutoff = min_cutoff
        self.beta       = beta
        self.d_cutoff   = d_cutoff
        self._x:  float | None = None
        self._dx: float        = 0.0
        self._t:  float | None = None

    def _alpha(self, cutoff: float, dt: float) -> float:
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def __call__(self, x: float) -> float:
        t = time.monotonic()

        if self._x is None:
            self._x = x
            self._t = t
            return x

        dt = max(t - self._t, 1e-6)
        self._t = t

        # Производная (скорость изменения)
        dx    = (x - self._x) / dt
        a_d   = self._alpha(self.d_cutoff, dt)
        self._dx = a_d * dx + (1.0 - a_d) * self._dx

        # Адаптивная частота среза — быстрое движение = меньше фильтрации
        cutoff = self.min_cutoff + self.beta * abs(self._dx)
        a      = self._alpha(cutoff, dt)
        self._x = a * x + (1.0 - a) * self._x
        return self._x

    def reset(self):
        self._x  = None
        self._dx = 0.0
        self._t  = None
