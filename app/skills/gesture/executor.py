"""
Жестовое управление мышью — относительный режим (trackpad-style).

Использует pynput вместо pyautogui: на macOS pyautogui отправляет
kCGEventMouseMoved даже во время drag, поэтому окна не перетаскиваются.
pynput корректно отправляет kCGEventLeftMouseDragged.

Жесты:
  grab        → курсор (полузакрытая ладонь — основной режим)
  open_palm   → курсор (ладонь полностью открыта)
  point       → курсор (указательный палец — legacy)
  fist        → mouseDown / drag
  two_fingers → скролл
  pinch ×1    → ЛКМ при отпускании
  pinch ×2    → ПКМ (двойной pinch быстрее 0.5 с)

Dwell-клик: держишь курсор 1 секунду без движения → автоклик (ЛКМ).
"""
import time
import math
from pynput.mouse import Button, Controller as MouseController
from .calibrator import GestureProfile
from .filters import OneEuroFilter

_mouse = MouseController()


def _get_screen_size() -> tuple[int, int]:
    try:
        import pyautogui
        return pyautogui.size()
    except Exception:
        return 1920, 1080


SCREEN_W, SCREEN_H = _get_screen_size()
SCROLL_DELAY  = 0.12
DWELL_TIME    = 1.0     # секунд неподвижности для dwell-клика
DWELL_RADIUS  = 0.015   # радиус неподвижности (нормализованные координаты)


class GestureExecutor:

    def __init__(self, profile: GestureProfile | None = None):
        p = profile or GestureProfile.load()
        self.smoothing   = p.smoothing
        self.invert_x    = p.invert_x
        self.sensitivity = p.sensitivity
        self._drag_hold  = p.drag_hold

        # Относительный режим
        self._prev_x: float | None = None
        self._prev_y: float | None = None

        # One Euro Filter вместо EMA
        self._filter_x = OneEuroFilter(min_cutoff=0.8, beta=0.05)
        self._filter_y = OneEuroFilter(min_cutoff=0.8, beta=0.05)

        # Скорость курсора (landmark 9 менее подвижен → нужна выше скорость)
        self.speed = 4.0

        # Сглаживание — переопределяем дефолт независимо от сохранённого профиля
        self.smoothing = 0.5

        # Drag
        self._dragging = False

        # Dwell click
        self._dwell_x    = 0.0
        self._dwell_y    = 0.0
        self._dwell_start: float | None = None
        self._dwell_done = False

        # Скролл
        self._last_scroll_t = 0.0

        # Состояние жеста
        self._last_gesture  = ""
        self._gesture_start = 0.0
        self._click_done    = False

        # Двойной pinch → ПКМ
        self._last_pinch_release_t = 0.0

    def apply_profile(self, profile: GestureProfile):
        self.smoothing   = profile.smoothing
        self.invert_x    = profile.invert_x
        self.sensitivity = profile.sensitivity
        self._drag_hold  = profile.drag_hold

    # ── Утилиты ──────────────────────────────────────────────────────────────

    def _reset_pos(self):
        self._prev_x = None
        self._filter_x.reset()
        self._filter_y.reset()

    # ── Dwell ─────────────────────────────────────────────────────────────────

    def _update_dwell(self, x: float, y: float) -> bool:
        dist = math.hypot(x - self._dwell_x, y - self._dwell_y)
        if dist > DWELL_RADIUS:
            self._dwell_x     = x
            self._dwell_y     = y
            self._dwell_start = time.time()
            self._dwell_done  = False
            return False
        if self._dwell_done:
            return False
        if self._dwell_start and (time.time() - self._dwell_start) >= DWELL_TIME:
            _mouse.click(Button.left)
            self._dwell_done = True
            print("🖱  dwell click")
            return True
        return False

    # ── Движение (относительное) ──────────────────────────────────────────────

    def _rel_move(self, x: float, y: float):
        # One Euro Filter — адаптивное сглаживание
        sx = self._filter_x(x)
        sy = self._filter_y(y)

        if self._prev_x is None:
            self._prev_x, self._prev_y = sx, sy
            return

        dx = (sx - self._prev_x) * self.speed * SCREEN_W
        dy = (sy - self._prev_y) * self.speed * SCREEN_H

        if self.invert_x:
            dx = -dx

        self._prev_x, self._prev_y = sx, sy

        # Dead zone: убираем микро-дрожание < 3px
        dist_sq = dx * dx + dy * dy
        if dist_sq <= 9:
            return

        # Абсолютное перемещение с клампингом
        cx, cy = _mouse.position
        nx = max(0, min(SCREEN_W - 1, cx + int(dx)))
        ny = max(0, min(SCREEN_H - 1, cy + int(dy)))
        _mouse.position = (nx, ny)

    # ── Главный обработчик ────────────────────────────────────────────────────

    def handle(self, gesture: str, x: float, y: float):
        now = time.time()

        if gesture != self._last_gesture:
            if self._dragging and gesture != "fist":
                _mouse.release(Button.left)
                self._dragging = False
                print("🖱  drag end")
            self._last_gesture  = gesture
            self._gesture_start = now
            self._click_done    = False
            self._reset_pos()

        held = now - self._gesture_start

        if gesture in ("grab", "open_palm", "point"):
            # grab  — полузакрытая ладонь (основной режим)
            # open_palm — ладонь полностью открыта (тоже двигает)
            # point — указательный палец (оставлен для совместимости)
            self._rel_move(x, y)
            self._update_dwell(x, y)

        elif gesture == "fist":
            # 0.2с settle — рука ещё движется при закрытии кулака
            if held < 0.20:
                self._reset_pos()
            else:
                if not self._dragging:
                    _mouse.press(Button.left)
                    self._dragging = True
                    print("🖱  drag start")
                self._rel_move(x, y)

        elif gesture == "two_fingers":
            if now - self._last_scroll_t > SCROLL_DELAY:
                amount = int(3 * self.sensitivity)
                if y < 0.4:
                    _mouse.scroll(0, amount)
                elif y > 0.6:
                    _mouse.scroll(0, -amount)
                self._last_scroll_t = now

        elif gesture == "pinch":
            pass  # клик при отпускании → handle_pinch_release()

        # unknown / "—" — ничего, позиция уже сброшена выше

    def handle_pinch_release(self):
        """Вызывать когда pinch → другой жест (кроме fist).
        Одиночный pinch → ЛКМ. Двойной pinch (< 0.5с) → ПКМ."""
        if self._click_done or self._dragging:
            return
        now = time.time()
        dt  = now - self._last_pinch_release_t
        self._last_pinch_release_t = now
        self._click_done = True
        if dt < 0.5:
            _mouse.click(Button.right)
            print("🖱  double pinch → right click")
        else:
            _mouse.click(Button.left)
            print("🖱  pinch click")

    # ── Свойства ──────────────────────────────────────────────────────────────

    @property
    def dwell_progress(self) -> float:
        """0..1 — прогресс dwell-клика для визуального индикатора."""
        if self._dwell_start is None or self._dwell_done:
            return 0.0
        return min(1.0, (time.time() - self._dwell_start) / DWELL_TIME)
