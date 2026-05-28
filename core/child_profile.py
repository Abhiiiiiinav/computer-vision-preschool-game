"""
ChildProfile — Child Profile Management
==========================================
Loads and saves child profiles from /data/profiles.json.
A profile contains: child name, age, avatar colour, and session history.

Usage:
    from core.child_profile import ChildProfileManager
    manager = ChildProfileManager()
    child_id = manager.add_child("Aanya", age=5, avatar_colour="#FF6B9D")
    profile = manager.get_child(child_id)
    all_children = manager.get_all_children()
"""

import os
import json
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
PROFILES_PATH = os.path.join(DATA_DIR, "profiles.json")


# Default avatar colours — bright, child-friendly colours
AVATAR_COLOURS = [
    "#FF6B9D",  # Pink
    "#4ECDC4",  # Teal
    "#FFE66D",  # Yellow
    "#A8E6CF",  # Mint
    "#FF8B94",  # Coral
    "#B8A9C9",  # Lavender
    "#F7DC6F",  # Gold
    "#85C1E9",  # Sky blue
    "#F1948A",  # Salmon
    "#82E0AA",  # Lime green
]


class ChildProfile:
    """Represents a single child's profile."""

    def __init__(
        self,
        child_id: str,
        name: str,
        age: int,
        avatar_colour: str,
        session_ids: Optional[List[str]] = None,
        created_date: Optional[str] = None,
        badges: Optional[List[str]] = None,
        total_xp: int = 0,
    ):
        self.child_id = child_id
        self.name = name
        self.age = age
        self.avatar_colour = avatar_colour
        self.session_ids = session_ids or []
        self.created_date = created_date or datetime.now().isoformat()
        self.badges = badges or []
        self.total_xp = total_xp

    def to_dict(self) -> Dict[str, Any]:
        """Serialize profile to dictionary."""
        return {
            "child_id": self.child_id,
            "name": self.name,
            "age": self.age,
            "avatar_colour": self.avatar_colour,
            "session_ids": self.session_ids,
            "created_date": self.created_date,
            "badges": self.badges,
            "total_xp": self.total_xp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChildProfile':
        """Deserialize profile from dictionary."""
        return cls(
            child_id=data["child_id"],
            name=data["name"],
            age=data["age"],
            avatar_colour=data.get("avatar_colour", AVATAR_COLOURS[0]),
            session_ids=data.get("session_ids", []),
            created_date=data.get("created_date"),
            badges=data.get("badges", []),
            total_xp=data.get("total_xp", 0),
        )

    def add_session(self, session_id: str) -> None:
        """Record a completed session ID."""
        self.session_ids.append(session_id)

    def get_initials(self) -> str:
        """Get child's initials for avatar display."""
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[0].upper() if self.name else "?"


class ChildProfileManager:
    """Manages loading, saving, and querying child profiles."""

    def __init__(self, profiles_path: Optional[str] = None):
        """Initialize profile manager.

        Args:
            profiles_path: Path to profiles.json. Defaults to /data/profiles.json.
        """
        self.profiles_path = profiles_path or PROFILES_PATH
        os.makedirs(os.path.dirname(self.profiles_path), exist_ok=True)
        self._profiles: Dict[str, ChildProfile] = {}
        self._load()

    def _load(self) -> None:
        """Load profiles from disk."""
        if not os.path.exists(self.profiles_path):
            self._profiles = {}
            return

        try:
            with open(self.profiles_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self._profiles = {}
            for child_data in data.get("children", []):
                profile = ChildProfile.from_dict(child_data)
                self._profiles[profile.child_id] = profile

            print(f"[ChildProfile] Loaded {len(self._profiles)} profiles")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"[ChildProfile] Warning: Could not load profiles: {e}")
            self._profiles = {}

    def _save(self) -> None:
        """Save all profiles to disk."""
        data = {
            "children": [p.to_dict() for p in self._profiles.values()],
            "last_updated": datetime.now().isoformat(),
        }

        with open(self.profiles_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_child(
        self,
        name: str,
        age: int,
        avatar_colour: Optional[str] = None,
    ) -> str:
        """Add a new child profile.

        Args:
            name: Child's name.
            age: Child's age (typically 3-7).
            avatar_colour: Hex colour for avatar. Auto-assigned if None.

        Returns:
            The new child's unique ID.

        Raises:
            ValueError: If name is empty or age is out of range.
        """
        if not name or not name.strip():
            raise ValueError("Child name cannot be empty")
        if not (2 <= age <= 10):
            raise ValueError(f"Age {age} is out of range (2-10)")

        child_id = str(uuid.uuid4())[:8]  # Short UUID for easier display

        if avatar_colour is None:
            colour_index = len(self._profiles) % len(AVATAR_COLOURS)
            avatar_colour = AVATAR_COLOURS[colour_index]

        profile = ChildProfile(
            child_id=child_id,
            name=name.strip(),
            age=age,
            avatar_colour=avatar_colour,
        )

        self._profiles[child_id] = profile
        self._save()

        print(f"[ChildProfile] Added child: {name} (ID: {child_id})")
        return child_id

    def get_child(self, child_id: str) -> Optional[ChildProfile]:
        """Get a child profile by ID."""
        return self._profiles.get(child_id)

    def get_all_children(self) -> List[ChildProfile]:
        """Get all child profiles, sorted by name."""
        return sorted(self._profiles.values(), key=lambda p: p.name.lower())

    def update_child(self, profile: ChildProfile) -> None:
        """Update an existing profile and save."""
        self._profiles[profile.child_id] = profile
        self._save()

    def remove_child(self, child_id: str) -> bool:
        """Remove a child profile.

        Returns:
            True if removed, False if not found.
        """
        if child_id in self._profiles:
            name = self._profiles[child_id].name
            del self._profiles[child_id]
            self._save()
            print(f"[ChildProfile] Removed child: {name}")
            return True
        return False

    def add_session_to_child(self, child_id: str, session_id: str) -> bool:
        """Record a session ID in a child's profile.

        Returns:
            True if recorded, False if child not found.
        """
        profile = self._profiles.get(child_id)
        if profile:
            profile.add_session(session_id)
            self._save()
            return True
        return False
