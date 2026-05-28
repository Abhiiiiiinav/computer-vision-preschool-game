"""
Teacher Authentication System
==============================
PIN-based authentication for teachers to access the admin panel.
Stores credentials in data/teachers.json with SHA-256 hashed PINs.
"""

import os
import json
import hashlib
from typing import List, Optional, Dict


# Default path for teacher credentials
DEFAULT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "teachers.json"
)


class TeacherAuth:
    """Manages teacher authentication with PIN-based login."""

    def __init__(self, credentials_path: str = DEFAULT_PATH):
        self.credentials_path = credentials_path
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create credentials file with default teacher if it doesn't exist."""
        if not os.path.exists(self.credentials_path):
            os.makedirs(os.path.dirname(self.credentials_path), exist_ok=True)
            default_teacher = {
                "name": "Teacher",
                "pin_hash": self._hash_pin("1234"),
            }
            self._save([default_teacher])

    def _hash_pin(self, pin: str) -> str:
        """Hash a PIN using SHA-256."""
        return hashlib.sha256(pin.encode()).hexdigest()

    def _load(self) -> List[Dict]:
        """Load teacher credentials from file."""
        try:
            with open(self.credentials_path, "r") as f:
                data = json.load(f)
            return data.get("teachers", [])
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save(self, teachers: List[Dict]):
        """Save teacher credentials to file."""
        os.makedirs(os.path.dirname(self.credentials_path), exist_ok=True)
        with open(self.credentials_path, "w") as f:
            json.dump({"teachers": teachers}, f, indent=2)

    def verify_pin(self, name: str, pin: str) -> bool:
        """Verify a teacher's PIN.

        Args:
            name: Teacher name (case-insensitive)
            pin: PIN to verify

        Returns:
            True if credentials are valid
        """
        teachers = self._load()
        pin_hash = self._hash_pin(pin)

        for teacher in teachers:
            if teacher["name"].lower() == name.lower() and teacher["pin_hash"] == pin_hash:
                return True
        return False

    def add_teacher(self, name: str, pin: str) -> bool:
        """Add a new teacher.

        Args:
            name: Teacher name
            pin: 4-digit PIN

        Returns:
            True if added successfully, False if name already exists
        """
        if not name or not pin or len(pin) < 4:
            return False

        teachers = self._load()

        # Check for duplicate name
        for teacher in teachers:
            if teacher["name"].lower() == name.lower():
                return False

        teachers.append({
            "name": name.strip(),
            "pin_hash": self._hash_pin(pin),
        })
        self._save(teachers)
        return True

    def get_all_teachers(self) -> List[str]:
        """Get list of all teacher names."""
        teachers = self._load()
        return [t["name"] for t in teachers]

    def remove_teacher(self, name: str) -> bool:
        """Remove a teacher by name.

        Args:
            name: Teacher name (case-insensitive)

        Returns:
            True if removed, False if not found
        """
        teachers = self._load()
        original_count = len(teachers)
        teachers = [t for t in teachers if t["name"].lower() != name.lower()]

        if len(teachers) < original_count:
            self._save(teachers)
            return True
        return False
