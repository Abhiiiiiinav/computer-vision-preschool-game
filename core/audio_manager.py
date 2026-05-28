"""
AudioManager — Thread-safe TTS narration for all modules
==========================================================
Wraps pyttsx3 in a background thread so narration never blocks the game loop.
Every module uses say() for instructions, labels, and feedback.

Usage:
    from core.audio_manager import AudioManager
    audio = AudioManager.get_instance()
    audio.say("Find the red circle!")
    audio.stop()  # interrupt current speech
"""

import threading
import queue
import time
import atexit
from typing import Optional


# Try importing pyttsx3
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("[AudioManager] pyttsx3 not installed - running in silent mode")


class AudioManager:
    """Singleton thread-safe text-to-speech manager.

    All speech runs on a dedicated daemon thread so it never blocks
    the Pygame game loop. Queued messages are spoken in order;
    calling stop() cancels the current utterance immediately.
    """

    _instance: Optional['AudioManager'] = None
    _lock = threading.Lock()

    # ─── SINGLETON ────────────────────────────────────────

    @classmethod
    def get_instance(cls) -> 'AudioManager':
        """Get or create the singleton AudioManager."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Shutdown and reset the singleton (call between modules)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.shutdown()
                cls._instance = None

    # ─── INIT ─────────────────────────────────────────────

    def __init__(self):
        self._queue: queue.Queue = queue.Queue()
        self._engine = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._rate = 145          # child-friendly speaking rate
        self._volume = 1.0
        self._speaking = False

        if TTS_AVAILABLE:
            self._start_worker()

    def _start_worker(self) -> None:
        """Start the background TTS worker thread."""
        self._running = True
        self._thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._thread.start()
        atexit.register(self.shutdown)
        print("[AudioManager] TTS worker started")

    def _worker_loop(self) -> None:
        """Background thread: init engine, process queue forever."""
        try:
            self._engine = pyttsx3.init()
            self._engine.setProperty('rate', self._rate)
            self._engine.setProperty('volume', self._volume)

            # Use a child-friendly voice if available
            voices = self._engine.getProperty('voices')
            for v in voices:
                # Prefer female voices (often friendlier for young children)
                if 'female' in v.name.lower() or 'zira' in v.name.lower():
                    self._engine.setProperty('voice', v.id)
                    break
        except Exception as e:
            print(f"[AudioManager] Engine init failed: {e}")
            self._running = False
            return

        while self._running:
            try:
                # Block for up to 0.1s waiting for next message
                text = self._queue.get(timeout=0.1)
            except queue.Empty:
                continue

            if text is None:  # Poison pill = shutdown
                break

            try:
                self._speaking = True
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception as e:
                print(f"[AudioManager] Speech error: {e}")
            finally:
                self._speaking = False
                self._queue.task_done()

        # Cleanup engine
        try:
            if self._engine:
                self._engine.stop()
        except Exception:
            pass

    # ─── PUBLIC API ───────────────────────────────────────

    def say(self, text: str) -> None:
        """Queue text for narration. Non-blocking.

        Args:
            text: The text to speak aloud.
        """
        if not TTS_AVAILABLE or not self._running:
            print(f"[AudioManager] (silent) {text}")
            return

        self._queue.put(text)

    def say_now(self, text: str) -> None:
        """Clear queue and speak this text immediately.

        Use for urgent feedback like "Correct!" or "Try again!"
        """
        self.stop()
        self.say(text)

    def stop(self) -> None:
        """Stop current speech and clear the queue."""
        if not self._running:
            return

        # Drain the queue
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                break

        # Try to stop current utterance
        try:
            if self._engine:
                self._engine.stop()
        except Exception:
            pass

    def is_speaking(self) -> bool:
        """Check if currently speaking."""
        return self._speaking

    def set_rate(self, rate: int) -> None:
        """Set speech rate (words per minute). Default 145 for children."""
        self._rate = rate
        if self._engine:
            try:
                self._engine.setProperty('rate', rate)
            except Exception:
                pass

    def set_volume(self, volume: float) -> None:
        """Set volume (0.0 to 1.0)."""
        self._volume = max(0.0, min(1.0, volume))
        if self._engine:
            try:
                self._engine.setProperty('volume', self._volume)
            except Exception:
                pass

    def shutdown(self) -> None:
        """Shutdown the TTS worker thread cleanly."""
        if not self._running:
            return
        self._running = False
        self._queue.put(None)  # Poison pill
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._thread = None
        print("[AudioManager] Shutdown complete")

    @property
    def available(self) -> bool:
        """True if TTS is available and running."""
        return TTS_AVAILABLE and self._running
