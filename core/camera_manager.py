"""
CameraManager — Singleton Camera Access for All Modules
=========================================================
Every module imports this class — none initialise the webcam themselves.
Prevents the bug where two modules try to open the same camera device.

Usage:
    from core.camera_manager import CameraManager
    cam = CameraManager.get_instance()
    frame = cam.get_frame()
    cam.release()
"""

import cv2  # type: ignore[import-untyped]
import sys
import time
import threading
import numpy as np  # type: ignore[import-untyped]
from typing import Optional, Tuple


class CameraManager:
    """Singleton camera manager — initialises the webcam once for all modules.

    Args:
        camera_id: Camera device index (default: 0).
        width: Capture width in pixels (default: 640).
        height: Capture height in pixels (default: 480).
        fps: Target FPS (default: 30).
        threaded: Use threaded capture for better FPS (default: True).
    """

    _instance: Optional['CameraManager'] = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(
        cls,
        camera_id: int = 0,
        width: int = 640,
        height: int = 480,
        fps: int = 30,
        threaded: bool = True
    ) -> 'CameraManager':
        """Get or create the singleton camera instance."""
        with cls._lock:
            if cls._instance is None or not cls._instance.is_opened():
                cls._instance = cls(camera_id, width, height, fps, threaded)
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Release and reset the singleton (used when switching modules)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.release()
                cls._instance = None

    def __init__(
        self,
        camera_id: int = 0,
        width: int = 640,
        height: int = 480,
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
        self._frame_lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._running = False

        # Stats
        self._frame_count = 0
        self._start_time = 0.0
        self._fps_counter = 0
        self._fps_time = 0.0
        self._current_fps = 0.0

        self._initialize()

    def _open_camera_with_timeout(self, camera_id: int, backend_id: int, timeout: float = 5.0) -> Optional[cv2.VideoCapture]:
        """Try to open a camera with a timeout to prevent infinite hangs."""
        result: list = [None]

        def _open() -> None:
            cap = cv2.VideoCapture(camera_id, backend_id)
            result[0] = cap

        t = threading.Thread(target=_open, daemon=True)
        t.start()
        t.join(timeout=timeout)

        if t.is_alive():
            return None

        cap = result[0]
        if cap is not None and cap.isOpened():
            return cap

        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
        return None

    def _initialize(self, retries: int = 1, delay: float = 0.3) -> None:
        """Initialize camera with retry logic and multi-backend fallback.
        
        ALL backends use thread-based timeouts to prevent hangs.
        On Windows, cv2.VideoCapture(0) without a backend can hang
        indefinitely, so we always specify a backend explicitly.
        """
        print(f"[CameraManager] Initializing camera {self.camera_id}...")

        if sys.platform == 'win32':
            backends = [
                (cv2.CAP_DSHOW,  "DirectShow",        3.0),
                (cv2.CAP_MSMF,   "Media Foundation",  4.0),
                (cv2.CAP_ANY,    "CAP_ANY",           4.0),
            ]
        else:
            backends = [
                (cv2.CAP_ANY,    "Auto",              4.0),
            ]

        # Try the configured camera_id first, then try index 1 as fallback
        indices_to_try = [self.camera_id]
        if self.camera_id == 0:
            indices_to_try.append(1)

        for cam_idx in indices_to_try:
            for backend_id, backend_name, timeout in backends:
                for attempt in range(retries):
                    label = f"{backend_name} idx={cam_idx}"
                    print(f"[CameraManager] Trying {label} (attempt {attempt + 1})...")

                    cap = self._open_camera_with_timeout(cam_idx, backend_id, timeout=timeout)

                    if cap is not None and cap.isOpened():
                        # Verify we can actually read a frame
                        ret, test_frame = cap.read()
                        if ret and test_frame is not None and test_frame.size > 0:
                            self._cap = cap
                            self.camera_id = cam_idx  # update to the working index
                            print(f"[CameraManager] Camera opened via {label}")
                            break
                        else:
                            print(f"[CameraManager] {label} opened but can't read frames")
                            try:
                                cap.release()
                            except Exception:
                                pass

                    print(f"[CameraManager] {label} failed.")
                    time.sleep(delay)
                if self._cap is not None and self._cap.isOpened():
                    break
            if self._cap is not None and self._cap.isOpened():
                break

        if self._cap is None or not self._cap.isOpened():
            raise RuntimeError(
                f"Could not open camera {self.camera_id}.\n"
                f"Tips: Check connection, try index 1 or 2, close other camera apps."
            )

        # At this point self._cap is guaranteed non-None
        cap_ref = self._cap

        # Set resolution and FPS
        cap_ref.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap_ref.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap_ref.set(cv2.CAP_PROP_FPS, self.target_fps)

        time.sleep(0.5)

        # Warmup
        print("[CameraManager] Warming up camera...")
        warmup_frame = None
        for i in range(30):
            ret, frame = cap_ref.read()
            if ret and frame is not None and frame.size > 0:
                warmup_frame = frame
                print(f"[CameraManager] Warmup complete after {i + 1} reads")
                break
            time.sleep(0.1)

        if warmup_frame is not None:
            self.height, self.width = warmup_frame.shape[:2]
        else:
            self.width = int(cap_ref.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(cap_ref.get(cv2.CAP_PROP_FRAME_HEIGHT))

        self._start_time = time.monotonic()
        self._fps_time = time.monotonic()

        # Start threaded capture
        if self.threaded:
            self._running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()
            for _ in range(20):
                with self._frame_lock:
                    if self._frame is not None:
                        break
                time.sleep(0.1)

        print(f"[CameraManager] Ready: {self.width}x{self.height} @ {self.target_fps}fps")

    def _capture_loop(self) -> None:
        """Continuously capture frames in background thread."""
        while self._running and self._cap is not None:
            ret, frame = self._cap.read()
            with self._frame_lock:
                self._ret = ret
                self._frame = frame
            if not ret:
                time.sleep(0.01)

    def get_frame(self) -> Optional[np.ndarray]:
        """Get the latest camera frame.

        Returns:
            Frame as numpy array (BGR), or None if capture failed.
        """
        if self.threaded:
            with self._frame_lock:
                frame = self._frame.copy() if self._frame is not None else None
        else:
            if self._cap is None:
                return None
            ret, frame = self._cap.read()
            if not ret:
                return None

        if frame is not None:
            self._frame_count += 1
            self._fps_counter += 1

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

    def get_resolution(self) -> Tuple[int, int]:
        """Get actual capture resolution as (width, height)."""
        return (self.width, self.height)

    def is_opened(self) -> bool:
        """Check if camera is still opened."""
        return self._cap is not None and self._cap.isOpened()

    def release(self) -> None:
        """Release camera and stop capture thread."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        print(f"[CameraManager] Camera {self.camera_id} released. "
              f"Frames: {self._frame_count}")

    def __del__(self) -> None:
        """Ensure camera is released on garbage collection."""
        try:
            self.release()
        except Exception:
            pass
