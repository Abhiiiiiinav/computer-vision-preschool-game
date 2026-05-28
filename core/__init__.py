"""
Core — Shared classes used by all educational modules.

Classes:
    CameraManager     — Singleton webcam access
    ProfileManager    — Teacher/Class/Student/Achievement management
    SessionLogger     — JSON session logging (legacy)
    ChildProfile      — Child profile management (legacy)
    ScoreEngine       — Universal scoring and XP (Week 6)
    BadgeSystem       — Achievement badges (Week 6)
    EmotionDetector   — FER-based emotion detection (Week 3)
"""

# CameraManager requires opencv-python; import safely so modules
# that don't need the camera still work when cv2 is absent.
try:
    from .camera_manager import CameraManager
except ImportError:
    CameraManager = None  # type: ignore[assignment,misc]

from .session_logger import SessionLogger
from .child_profile import ChildProfileManager
from .profile_manager import ProfileManager

