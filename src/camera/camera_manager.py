"""
CameraManager — Camera Capture Module
=======================================
Handles webcam initialization, frame capture, threading, and error recovery.

Usage:
    from src.camera.camera_manager import CameraManager
    cam = CameraManager(camera_id=0, width=1280, height=720)
    frame = cam.read_frame()
    cam.release()
"""

import cv2
import time
import threading
import numpy as np
from typing import Optional, Tuple


class CameraManager:
    """Manages camera capture with threading and error recovery.

    Args:
        camera_id: Camera device index (default: 0).
        width: Capture width in pixels (default: 1280).
        height: Capture height in pixels (default: 720).
        fps: Target FPS (default: 30).
        threaded: Use threaded capture for better FPS (default: True).
    """

    def __init__(
        self,
        camera_id: int = 0,
        width: int = 1280,
        height: int = 720,
        fps: int = 30,
        threaded: bool = True
    ):
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.target_fps = fps
        self.threaded = threaded

        self._cap: Optional[cv2.VideoCapture] = None
        self._frame: Optional[np.ndarray] = None
        self._ret: bool = False
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._running = False

        # Stats
        self._frame_count = 0
        self._start_time = 0.0
        self._fps_counter = 0
        self._fps_time = 0.0
        self._current_fps = 0.0

        self._initialize()

    def _initialize(self, retries: int = 3, delay: float = 2.0) -> None:
        """Initialize camera with retry logic."""
        for attempt in range(retries):
            self._cap = cv2.VideoCapture(self.camera_id)
            if self._cap.isOpened():
                break
            print(f"[WARN] Camera {self.camera_id} — attempt {attempt + 1}/{retries} failed.")
            time.sleep(delay)

        if not self._cap or not self._cap.isOpened():
            raise RuntimeError(
                f"Could not open camera {self.camera_id} after {retries} attempts.\n"
                f"Tips: Check connection, try index 1 or 2, close other camera apps."
            )

        # Set resolution and FPS
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._cap.set(cv2.CAP_PROP_FPS, self.target_fps)

        # Read actual values
        self.width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        self._start_time = time.monotonic()
        self._fps_time = time.monotonic()

        # Start threaded capture
        if self.threaded:
            self._running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()

        print(f"[INFO] Camera {self.camera_id} opened: {self.width}x{self.height}")

    def _capture_loop(self) -> None:
        """Continuously capture frames in background thread."""
        while self._running:
            ret, frame = self._cap.read()
            with self._lock:
                self._ret = ret
                self._frame = frame
            if not ret:
                time.sleep(0.01)

    def read_frame(self) -> Optional[np.ndarray]:
        """Read the latest frame.

        Returns:
            Frame as numpy array (BGR), or None if capture failed.
        """
        if self.threaded:
            with self._lock:
                frame = self._frame.copy() if self._frame is not None else None
        else:
            ret, frame = self._cap.read()
            if not ret:
                return None

        if frame is not None:
            self._frame_count += 1
            self._fps_counter += 1

            # Update FPS every 30 frames
            if self._fps_counter >= 30:
                now = time.monotonic()
                elapsed = now - self._fps_time
                self._current_fps = self._fps_counter / elapsed if elapsed > 0 else 0
                self._fps_time = now
                self._fps_counter = 0

        return frame

    def get_fps(self) -> float:
        """Get current measured FPS."""
        return self._current_fps

    def get_frame_count(self) -> int:
        """Get total frames captured."""
        return self._frame_count

    def get_uptime(self) -> float:
        """Get camera uptime in seconds."""
        return time.monotonic() - self._start_time

    def get_resolution(self) -> Tuple[int, int]:
        """Get actual capture resolution."""
        return (self.width, self.height)

    def is_opened(self) -> bool:
        """Check if camera is still opened."""
        return self._cap is not None and self._cap.isOpened()

    def release(self) -> None:
        """Release camera and stop capture thread."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        print(f"[INFO] Camera {self.camera_id} released. "
              f"Frames: {self._frame_count}, Uptime: {self.get_uptime():.1f}s")

    def __del__(self):
        self.release()
