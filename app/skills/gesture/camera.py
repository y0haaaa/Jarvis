import cv2
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class CameraInfo:
    index: int
    width: int
    height: int
    fps: float

    def __str__(self) -> str:
        return f"[{self.index}] {int(self.width)}x{int(self.height)} @ {self.fps:.0f}fps"


class CameraManager:

    def __init__(self, index: Optional[int] = None):
        self._cap: Optional[cv2.VideoCapture] = None
        self._cameras_cache: List[CameraInfo] = []

        self.refresh_cameras()

        # если индекс не задан — берём первую доступную
        if index is None:
            if not self._cameras_cache:
                raise RuntimeError("Камеры не найдены")
            index = self._cameras_cache[0].index

        self.open(index)

    # ─────────────────────────────────────────────
    # LIST DEVICES
    # ─────────────────────────────────────────────

    def refresh_cameras(self, max_check: int = 10) -> List[CameraInfo]:
        """Сканирует доступные камеры"""
        found = []

        for i in range(max_check):
            cap = cv2.VideoCapture(i)

            if not cap.isOpened():
                continue

            width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            fps = cap.get(cv2.CAP_PROP_FPS)

            found.append(
                CameraInfo(
                    index=i,
                    width=width,
                    height=height,
                    fps=fps if fps > 0 else 30
                )
            )

            cap.release()

        self._cameras_cache = found

        print("📷 Available cameras:")
        for cam in found:
            print("   ", cam)

        return found

    # ─────────────────────────────────────────────
    # GET CAMERA LIST
    # ─────────────────────────────────────────────

    def list_cameras(self) -> List[CameraInfo]:
        """Возвращает закешированный список камер"""
        return self._cameras_cache

    def get_camera(self, index: int) -> Optional[CameraInfo]:
        """Получить камеру по index"""
        for cam in self._cameras_cache:
            if cam.index == index:
                return cam
        return None

    # ─────────────────────────────────────────────
    # OPEN CAMERA
    # ─────────────────────────────────────────────

    def open(self, index: int):
        """Открывает камеру по индексу"""
        self.close()

        print(f"📷 Opening camera {index}...")

        self._cap = cv2.VideoCapture(index)

        if not self._cap.isOpened():
            raise RuntimeError(f"Камера {index} недоступна")

        self.index = index

        w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"📷 Camera {index} opened: {w}x{h}")

    # ─────────────────────────────────────────────
    # SWITCH CAMERA (SAFE)
    # ─────────────────────────────────────────────

    def switch(self, index: int):
        """Переключение камеры"""
        if self.get_camera(index) is None:
            raise ValueError(f"Camera {index} not found in list")

        self.open(index)

    # ─────────────────────────────────────────────
    # READ FRAME
    # ─────────────────────────────────────────────

    def read(self):
        if self._cap is None:
            return False, None
        return self._cap.read()

    # ─────────────────────────────────────────────
    # CLOSE
    # ─────────────────────────────────────────────

    def close(self):
        if self._cap is not None:
            self._cap.release()
            self._cap = None