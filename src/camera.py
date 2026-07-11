"""Camera initialization and control."""

import sys

import cv2

from .config import CameraConfig


class Camera:
    """Wrapper around OpenCV VideoCapture."""

    def __init__(self, config: CameraConfig) -> None:
        self.config = config
        self._cap: cv2.VideoCapture | None = None

    def open(self) -> None:
        """Open the camera. Raises SystemExit on failure."""
        self._cap = cv2.VideoCapture(self.config.index)
        if not self._cap.isOpened():
            print(
                f"Error: Cannot open camera (index {self.config.index}).\n"
                "Check camera permission or try another camera index.",
                file=sys.stderr,
            )
            raise SystemExit(1)

    def read(self) -> tuple[bool, cv2.Mat | None]:
        """Read a frame from the camera.

        Returns:
            Tuple of (success, frame). Frame is None if failed.
        """
        if self._cap is None:
            return False, None
        return self._cap.read()

    def release(self) -> None:
        """Release the camera resource."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> "Camera":
        self.open()
        return self

    def __exit__(self, exc_type: type, exc_val: Exception, exc_tb: object) -> None:
        self.release()
