"""
ProfileManager — Unified Data Manager for the School System
==============================================================
Handles teachers, classes, students, sessions, and achievements.
All data lives in one file: data/school_data.json

Usage:
    from core.profile_manager import ProfileManager
    pm = ProfileManager()
    tid = pm.create_teacher("Ms. Sharma", pin="1234")
    cid = pm.create_class(tid, "Kindergarten A", "5-6")
    sid = pm.create_student(cid, "Aanya", 5)
    newly_earned = pm.log_session(sid, "memory_game", {...})
"""

import json
import os
import csv
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any

from core.data_schema import (
    create_empty_database, create_teacher,
    create_class, create_student,
)
from core.achievements_registry import ACHIEVEMENTS, ACHIEVEMENT_BY_ID


# Database file path
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "school_data.json"
)

AVATAR_ANIMALS = [
    "elephant", "tiger", "frog", "rabbit", "lion",
    "penguin", "owl", "bear", "fox", "deer",
]
AVATAR_COLORS = [
    "blue", "red", "green", "yellow", "purple",
    "orange", "pink", "teal", "coral", "amber",
]


class ProfileManager:
    """Central manager for the entire school data system."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.db = self._load()

    # ──────────────────────────────────────────────────────────
    # Database I/O
    # ──────────────────────────────────────────────────────────

    def _load(self) -> dict:
        """Load database from disk, or create empty one."""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"[ProfileManager] Warning: corrupt DB, creating fresh: {e}")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        db = create_empty_database()
        self._write(db)
        return db

    def _write(self, db: dict = None):
        """Persist database to disk."""
        if db is None:
            db = self.db
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=2, ensure_ascii=False)

    def _new_id(self, prefix: str) -> str:
        """Generate a short unique ID with a prefix."""
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    # ──────────────────────────────────────────────────────────
    # Teacher Management
    # ──────────────────────────────────────────────────────────

    def create_teacher(self, name: str, pin: str = "1234") -> str:
        """Create a new teacher and return their ID."""
        teacher_id = self._new_id("teacher")
        self.db["teachers"][teacher_id] = create_teacher(name, teacher_id, pin)
        self._write()
        print(f"[ProfileManager] Teacher created: {name} (ID: {teacher_id})")
        return teacher_id

    def verify_teacher_pin(self, teacher_id: str, pin: str) -> bool:
        """Verify a teacher's PIN."""
        teacher = self.db["teachers"].get(teacher_id)
        if not teacher:
            return False
        return teacher["pin"] == pin

    def get_teacher(self, teacher_id: str) -> Optional[dict]:
        """Get a teacher by ID."""
        return self.db["teachers"].get(teacher_id)

    def get_all_teachers(self) -> List[dict]:
        """Get all teachers sorted by name."""
        teachers = list(self.db["teachers"].values())
        return sorted(teachers, key=lambda t: t["name"])

    # ──────────────────────────────────────────────────────────
    # Class Management
    # ──────────────────────────────────────────────────────────

    def create_class(self, teacher_id: str, class_name: str,
                     age_range: str = "5-6") -> str:
        """Create a class under a teacher and return the class ID."""
        class_id = self._new_id("class")
        self.db["classes"][class_id] = create_class(
            class_name, class_id, teacher_id, age_range
        )
        self.db["teachers"][teacher_id]["class_ids"].append(class_id)
        self._write()
        print(f"[ProfileManager] Class created: {class_name}")
        return class_id

    def get_class(self, class_id: str) -> Optional[dict]:
        """Get a class by ID."""
        return self.db["classes"].get(class_id)

    def get_teacher_classes(self, teacher_id: str) -> List[dict]:
        """Get all classes belonging to a teacher."""
        teacher = self.get_teacher(teacher_id)
        if not teacher:
            return []
        return [
            self.db["classes"][cid]
            for cid in teacher["class_ids"]
            if cid in self.db["classes"]
        ]

    # ──────────────────────────────────────────────────────────
    # Student Management
    # ──────────────────────────────────────────────────────────

    def _assign_unique_avatar(self, class_id: str):
        """Assign next available animal+colour combo unique within the class."""
        existing = set()
        cls = self.db["classes"].get(class_id, {})
        for sid in cls.get("student_ids", []):
            s = self.db["students"].get(sid, {})
            existing.add((s.get("avatar_animal"), s.get("avatar_color")))

        for animal in AVATAR_ANIMALS:
            for color in AVATAR_COLORS:
                if (animal, color) not in existing:
                    return animal, color

        # Fallback if all 100 combos used
        return "elephant", "blue"

    def create_student(self, class_id: str, name: str, age: int) -> str:
        """Create a student in a class and return their ID."""
        student_id = self._new_id("student")
        animal, color = self._assign_unique_avatar(class_id)
        qr_code = f"ECD_{student_id}"

        self.db["students"][student_id] = create_student(
            name, student_id, class_id, age, animal, color, qr_code
        )
        self.db["classes"][class_id]["student_ids"].append(student_id)
        self._write()
        print(f"[ProfileManager] Student created: {name}")
        return student_id

    def bulk_import_from_csv(self, class_id: str, csv_path: str) -> List[str]:
        """Import students from CSV with columns: name, age."""
        if not os.path.exists(csv_path):
            print(f"[ProfileManager] CSV not found: {csv_path}")
            return []

        created_ids = []
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get("name", "").strip()
                age = int(row.get("age", 5))
                if name:
                    sid = self.create_student(class_id, name, age)
                    created_ids.append(sid)

        print(f"[ProfileManager] Bulk imported {len(created_ids)} students")
        return created_ids

    def bulk_create_numbered(self, class_id: str, count: int,
                             age: int = 5) -> List[str]:
        """Create N placeholder students named Student 01, Student 02, etc."""
        created_ids = []
        for i in range(1, count + 1):
            name = f"Student {str(i).zfill(2)}"
            sid = self.create_student(class_id, name, age)
            created_ids.append(sid)
        print(f"[ProfileManager] Created {count} placeholder students")
        return created_ids

    def rename_student(self, student_id: str, new_name: str,
                       new_age: Optional[int] = None):
        """Rename a student (and optionally update age)."""
        student = self.db["students"].get(student_id)
        if not student:
            return
        student["name"] = new_name
        if new_age is not None:
            student["age"] = new_age
        self._write()

    def get_student(self, student_id: str) -> Optional[dict]:
        """Get a student by ID."""
        return self.db["students"].get(student_id)

    def get_class_students(self, class_id: str) -> List[dict]:
        """Get all students in a class, sorted by name."""
        cls = self.db["classes"].get(class_id, {})
        students = [
            self.db["students"][sid]
            for sid in cls.get("student_ids", [])
            if sid in self.db["students"]
        ]
        return sorted(students, key=lambda s: s["name"])

    def find_student_by_qr(self, qr_string: str) -> Optional[dict]:
        """Find student by QR code string."""
        for student in self.db["students"].values():
            if student.get("qr_code") == qr_string:
                return student
        return None

    # ──────────────────────────────────────────────────────────
    # Session Logging
    # ──────────────────────────────────────────────────────────

    # Module-name to developmental-domain mapping
    DOMAIN_MAP = {
        "shape_matching": "gross_motor",
        "ball_tracking": "gross_motor",
        "memory_game": "cognitive",
        "whos_that": "cognitive",
        "reading": "language",
        "grab_sort": "fine_motor",
        "empathy_training": "social_emotional",
    }

    def log_session(self, student_id: str, module_name: str,
                    metrics: dict) -> List[str]:
        """Log a completed session, update summary, check achievements.

        Args:
            student_id: ID of the student who played
            module_name: Name of the module (e.g. "memory_game")
            metrics: Module-specific metrics dict

        Returns:
            List of newly earned achievement IDs
        """
        student = self.db["students"].get(student_id)
        if not student:
            print(f"[ProfileManager] Student not found: {student_id}")
            return []

        session = {
            "session_id": self._new_id("session"),
            "module": module_name,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M"),
            "metrics": metrics,
        }

        # Keep only last 90 sessions
        student["sessions"].append(session)
        if len(student["sessions"]) > 90:
            student["sessions"] = student["sessions"][-90:]

        # Update summary stats
        self._update_summary(student, module_name, metrics)

        # Check and award achievements
        newly_earned = self._check_achievements(student, module_name, metrics)

        self._write()
        return newly_earned

    def _update_summary(self, student: dict, module_name: str, metrics: dict):
        """Update the summary block the teacher sees at a glance."""
        s = student["summary"]
        s["total_sessions"] += 1
        s["total_play_time_min"] += round(
            metrics.get("duration_s", metrics.get("duration", 0)) / 60, 1
        )
        s["last_played"] = datetime.now().strftime("%Y-%m-%d %H:%M")

        domain = self.DOMAIN_MAP.get(module_name)
        if not domain:
            return

        # Rolling weighted average: 70% old + 30% new
        new_score = metrics.get(
            "accuracy_pct",
            metrics.get("score_pct", metrics.get("accuracy", 0) * 100)
        )
        old_score = s["domain_scores"].get(domain, 0)
        s["domain_scores"][domain] = round(old_score * 0.7 + new_score * 0.3, 1)

    # ──────────────────────────────────────────────────────────
    # Achievement Checking
    # ──────────────────────────────────────────────────────────

    def _check_achievements(self, student: dict, module_name: str,
                            metrics: dict) -> List[str]:
        """Check all achievements for this student after a session."""
        earned = student["achievements"]
        newly = []
        sessions = student["sessions"]

        def award(achievement_id: str):
            if achievement_id not in earned:
                a = ACHIEVEMENT_BY_ID.get(achievement_id)
                if not a:
                    return
                earned[achievement_id] = {
                    "earned_date": datetime.now().strftime("%Y-%m-%d"),
                    "earned_time": datetime.now().strftime("%H:%M"),
                    "module": module_name,
                    "points": a["points"],
                    "tier": a["tier"],
                }
                newly.append(achievement_id)
                print(f"[Achievement] UNLOCKED: {a['name']} for {student['name']}")

        # ── Shape Matching achievements ──
        if module_name == "shape_matching":
            if metrics.get("shapes_matched", 0) >= 1:
                award("first_shape")
                award("hold_steady")
            if metrics.get("shapes_matched", 0) >= 5:
                award("shape_five")
            total_shapes = sum(
                s["metrics"].get("shapes_matched", 0)
                for s in sessions if s["module"] == "shape_matching"
            )
            if total_shapes >= 10:
                award("shape_ten")
            if (metrics.get("shapes_matched", 0) ==
                    metrics.get("shapes_attempted", 99) and
                    metrics.get("shapes_matched", 0) > 0):
                award("shape_perfect_session")
            if metrics.get("avg_similarity", 0) >= 0.90:
                award("shape_high_similarity")

        # ── Memory achievements ──
        elif module_name == "memory_game":
            if metrics.get("pairs_matched", 0) >= 1:
                award("first_match")
            if (metrics.get("wrong_flips", 1) == 0 and
                    metrics.get("pairs_matched", 0) >= 4):
                award("memory_no_mistakes")
            if (metrics.get("pairs_matched", 0) >= 6 and
                    metrics.get("duration_s", 999) <= 90):
                award("memory_speed")
            mem_sessions = sum(
                1 for s in sessions if s["module"] == "memory_game"
            )
            if mem_sessions >= 10:
                award("memory_ten_sessions")

        # ── Reading achievements ──
        elif module_name == "reading":
            total_correct = sum(
                s["metrics"].get("words_correct", 0)
                for s in sessions if s["module"] == "reading"
            )
            if total_correct >= 1:
                award("first_word")
            if total_correct >= 10:
                award("ten_words")
            if total_correct >= 50:
                award("fifty_words")
            if (metrics.get("words_correct", 0) ==
                    metrics.get("words_shown", 10) and
                    metrics.get("words_shown", 0) >= 8):
                award("perfect_reading_session")

        # ── Grab & Sort achievements ──
        elif module_name == "grab_sort":
            if metrics.get("total_correct", metrics.get("correct", 0)) >= 1:
                award("first_sort")
            acc = metrics.get("accuracy_pct",
                              metrics.get("accuracy", 0) * 100)
            if acc >= 80:
                award("sort_80")
            if (metrics.get("total_wrong", metrics.get("wrong_bins", 1)) == 0 and
                    metrics.get("total_correct", metrics.get("correct", 0)) >= 6):
                award("sort_no_wrong")
            if metrics.get("hard_sort_completed", False):
                award("triple_sort")
            colour_sorts = sum(
                s["metrics"].get("colour_sorts_correct", 0)
                for s in sessions if s["module"] == "grab_sort"
            )
            if colour_sorts >= 15:
                award("colour_master")

        # ── Empathy achievements ──
        elif module_name == "empathy_training":
            if metrics.get("correct", metrics.get("empathy_correct_ever", 0)) >= 1:
                award("first_emotion")
            if metrics.get("all_four_correct", False):
                award("all_four_emotions")
            if metrics.get("max_correct_streak", 0) >= 5:
                award("empathy_streak_5")
            if metrics.get("max_correct_streak", 0) >= 10:
                award("empathy_streak_10")
            if metrics.get("webcam_expression_correct", False):
                award("webcam_expression")

        return newly

    # ──────────────────────────────────────────────────────────
    # Teacher Dashboard Data
    # ──────────────────────────────────────────────────────────

    def get_teacher_dashboard(self, teacher_id: str) -> Optional[dict]:
        """Get all data the teacher dashboard needs."""
        teacher = self.get_teacher(teacher_id)
        if not teacher:
            return None

        classes = self.get_teacher_classes(teacher_id)
        result = {"teacher": teacher, "classes": []}

        for cls in classes:
            students = self.get_class_students(cls["class_id"])
            student_rows = []

            for s in students:
                achievements_earned = s.get("achievements", {})
                total_points = sum(
                    a.get("points", 0)
                    for a in achievements_earned.values()
                )
                student_rows.append({
                    "student_id": s["student_id"],
                    "name": s["name"],
                    "age": s["age"],
                    "avatar_animal": s["avatar_animal"],
                    "avatar_color": s["avatar_color"],
                    "last_played": s["summary"]["last_played"],
                    "total_sessions": s["summary"]["total_sessions"],
                    "domain_scores": s["summary"]["domain_scores"],
                    "achievements_count": len(achievements_earned),
                    "total_points": total_points,
                    "latest_achievement": (
                        list(achievements_earned.keys())[-1]
                        if achievements_earned else None
                    ),
                })

            result["classes"].append({
                "class_info": cls,
                "student_rows": student_rows,
            })

        return result

    def get_student_full_report(self, student_id: str) -> Optional[dict]:
        """Full detailed report for one student (teacher detail view)."""
        student = self.db["students"].get(student_id)
        if not student:
            return None

        earned_achievements = []
        for aid, data in student.get("achievements", {}).items():
            a = ACHIEVEMENT_BY_ID.get(aid, {})
            earned_achievements.append({
                **a,
                "earned_date": data.get("earned_date", ""),
                "earned_time": data.get("earned_time", ""),
            })

        # Sort by tier then date
        tier_order = {"platinum": 0, "gold": 1, "silver": 2, "bronze": 3}
        earned_achievements.sort(
            key=lambda x: (tier_order.get(x.get("tier"), 4),
                           x.get("earned_date", ""))
        )

        recent_sessions = student.get("sessions", [])[-10:][::-1]

        return {
            "student": student,
            "earned_achievements": earned_achievements,
            "unearned_count": len(ACHIEVEMENTS) - len(earned_achievements),
            "total_points": sum(
                a.get("points", 0) for a in earned_achievements
            ),
            "recent_sessions": recent_sessions,
            "domain_scores": student["summary"]["domain_scores"],
        }

    # ──────────────────────────────────────────────────────────
    # Compatibility shims for existing launcher
    # ──────────────────────────────────────────────────────────

    def get_all_children(self) -> list:
        """Backward-compatible: return all students as a flat list."""
        return sorted(
            self.db["students"].values(),
            key=lambda s: s["name"]
        )

    def get_child(self, child_id: str) -> Optional[dict]:
        """Backward-compatible alias for get_student."""
        return self.get_student(child_id)
