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
import sys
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

    def _open_camera_with_timeout(self, camera_id: int, backend_id: int, timeout: float = 5.0):
        """Try to open a camera with a timeout to prevent infinite hangs.

        Returns:
            cv2.VideoCapture or None if timed out / failed.
        """
        result = [None]

        def _open():
            cap = cv2.VideoCapture(camera_id, backend_id)
            result[0] = cap

        t = threading.Thread(target=_open, daemon=True)
        t.start()
        t.join(timeout=timeout)

        if t.is_alive():
            # Timed out — the VideoCapture call is hung
            return None

        cap = result[0]
        if cap is not None and cap.isOpened():
            return cap

        # Failed to open — release if partially created
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
        return None

    def _initialize(self, retries: int = 2, delay: float = 1.0) -> None:
        """Initialize camera with retry logic and multi-backend fallback on Windows."""
        print(f"[INFO] Initializing camera {self.camera_id}...")

        # On Windows, try DirectShow first (less likely to hang), then others
        # NOTE: DirectShow uses COM apartment threading — must open on main thread
        if sys.platform == 'win32':
            backends = [
                (cv2.CAP_DSHOW, "DirectShow", False),     # Open directly (COM)
                (cv2.CAP_MSMF, "Media Foundation", True),  # Use timeout (can hang)
                (cv2.CAP_ANY, "Auto", False),
            ]
        else:
            backends = [(cv2.CAP_ANY, "Auto", False)]

        for backend_id, backend_name, use_timeout in backends:
            for attempt in range(retries):
                print(f"[INFO] Trying {backend_name} backend (attempt {attempt + 1}/{retries})...")

                if use_timeout:
                    cap = self._open_camera_with_timeout(self.camera_id, backend_id, timeout=5.0)
                else:
                    # Open directly on main thread
                    cap = cv2.VideoCapture(self.camera_id, backend_id)
                    if not cap.isOpened():
                        cap.release()
                        cap = None

                if cap is not None:
                    self._cap = cap
                    print(f"[INFO] Camera opened via {backend_name} backend")
                    break
                print(f"[WARN] Camera {self.camera_id} ({backend_name}) — attempt {attempt + 1}/{retries} failed or timed out.")
                time.sleep(delay)
            if self._cap and self._cap.isOpened():
                break

        if not self._cap or not self._cap.isOpened():
            raise RuntimeError(
                f"Could not open camera {self.camera_id} after trying all backends.\n"
                f"Tips: Check connection, try index 1 or 2, close other camera apps."
            )

        # Set resolution and FPS
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._cap.set(cv2.CAP_PROP_FPS, self.target_fps)

        # Give the camera pipeline time to initialize after settings change
        time.sleep(1.0)

        # Warmup: read frames until the camera starts delivering data
        print(f"[INFO] Warming up camera {self.camera_id}...")
        warmup_frame = None
        for i in range(30):
            ret, frame = self._cap.read()
            if ret and frame is not None and frame.size > 0:
                warmup_frame = frame
                print(f"[INFO] Camera warmup complete after {i + 1} reads")
                break
            time.sleep(0.2)

        # Get resolution from the actual frame if possible (more reliable)
        if warmup_frame is not None:
            self.height, self.width = warmup_frame.shape[:2]
        else:
            self.width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"[WARN] Camera warmup did not produce frames. Resolution from driver: {self.width}x{self.height}")

        self._start_time = time.monotonic()
        self._fps_time = time.monotonic()

        # Start threaded capture
        if self.threaded:
            self._running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()
            # Wait for first frame from the thread
            for _ in range(20):
                with self._lock:
                    if self._frame is not None:
                        break
                time.sleep(0.1)

        print(f"[INFO] Camera {self.camera_id} ready: {self.width}x{self.height}")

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
