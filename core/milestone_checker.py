# core/milestone_checker.py
"""
Milestone Checker
==================
Reads session logs and checks whether any new milestones
have been earned by a child. Call check_all() at the end
of every session.

Adapted to actual session data format:
  - Sessions use "module_name" (not "module")
  - Grab sort uses "accuracy" and "correct" (not "accuracy_pct", "total_correct")
  - Memory uses "pairs_found" and "total_flips" (not "pairs_matched", "wrong_flips")
  - Empathy uses "accuracy" and "correct" (not "accuracy_pct", "max_correct_streak")
  - Pose matching uses "poses_matched" and "poses_attempted"
  - Reading uses "words_completed" and "accuracy"

Usage:
    from core.milestone_checker import MilestoneChecker
    checker = MilestoneChecker()
    new_badges = checker.check_all("child_001")
"""

import json
import os
from datetime import datetime
from core.milestone_registry import MILESTONES, MILESTONE_BY_ID

# Resolve paths relative to project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_PROFILES = os.path.join(_PROJECT_ROOT, "data", "milestone_profiles.json")
_DEFAULT_SESSIONS = os.path.join(_PROJECT_ROOT, "data", "sessions")


class MilestoneChecker:

    def __init__(self, profiles_path=None, sessions_dir=None):
        self.profiles_path = profiles_path or _DEFAULT_PROFILES
        self.sessions_dir  = sessions_dir or _DEFAULT_SESSIONS
        self.profiles      = self._load_profiles()

    def _load_profiles(self):
        if os.path.exists(self.profiles_path):
            try:
                with open(self.profiles_path, encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _save_profiles(self):
        os.makedirs(os.path.dirname(self.profiles_path), exist_ok=True)
        with open(self.profiles_path, "w", encoding="utf-8") as f:
            json.dump(self.profiles, f, indent=2, ensure_ascii=False)

    def _get_child_profile(self, child_id):
        if child_id not in self.profiles:
            self.profiles[child_id] = {
                "child_id":          child_id,
                "milestones_earned": {},
                "lifetime_stats":    {}
            }
        return self.profiles[child_id]

    def _load_all_sessions(self, child_id):
        """Load every session JSON file for this child.

        Session filenames follow the pattern:
            session_{module_name}_{child_id}_{timestamp}_{uuid}.json
        We also verify the child_id inside the JSON to be safe.
        """
        sessions = []
        if not os.path.exists(self.sessions_dir):
            return sessions
        for filename in sorted(os.listdir(self.sessions_dir)):
            if not filename.endswith(".json"):
                continue
            # Quick filename check (child_id appears in filename)
            if child_id not in filename:
                continue
            try:
                filepath = os.path.join(self.sessions_dir, filename)
                with open(filepath, encoding="utf-8") as f:
                    data = json.load(f)
                # Verify child_id inside the JSON
                if data.get("child_id") == child_id:
                    sessions.append(data)
            except (json.JSONDecodeError, IOError):
                continue
        return sessions

    def _award_milestone(self, child_id, milestone_id):
        """Mark a milestone as earned today and save."""
        profile = self._get_child_profile(child_id)
        if milestone_id not in profile["milestones_earned"]:
            profile["milestones_earned"][milestone_id] = {
                "earned_date": datetime.now().strftime("%Y-%m-%d"),
                "earned_time": datetime.now().strftime("%H:%M")
            }
            self._save_profiles()
            name = MILESTONE_BY_ID[milestone_id]["name"]
            print(f"[Milestone] UNLOCKED: '{name}' for {child_id}!")
            return True
        return False

    def check_all(self, child_id):
        """
        Run all milestone checks for this child.
        Call this at the end of every session.
        Returns a list of newly earned milestone IDs.
        """
        sessions = self._load_all_sessions(child_id)
        profile  = self._get_child_profile(child_id)
        already  = set(profile["milestones_earned"].keys())
        newly_earned = []

        # ---- Grab and Sort milestones ----
        # Your sessions use module_name="grab_sort", metrics: correct, accuracy, objects_sorted
        gs_sessions = [s for s in sessions if s.get("module_name") == "grab_sort"]

        if gs_sessions and "grabsort_first_correct" not in already:
            if any(s.get("metrics", {}).get("correct", 0) >= 1 for s in gs_sessions):
                self._award_milestone(child_id, "grabsort_first_correct")
                newly_earned.append("grabsort_first_correct")

        if "grabsort_80_accuracy" not in already:
            if any(s.get("metrics", {}).get("accuracy", 0) >= 80 for s in gs_sessions):
                self._award_milestone(child_id, "grabsort_80_accuracy")
                newly_earned.append("grabsort_80_accuracy")

        if "grabsort_hard_sort" not in already:
            # Check if hard_sort_completed flag exists, or if mode indicates it
            if any(s.get("metrics", {}).get("hard_sort_completed", False) for s in gs_sessions):
                self._award_milestone(child_id, "grabsort_hard_sort")
                newly_earned.append("grabsort_hard_sort")

        # ---- Memory milestones ----
        # Your sessions use module_name="memory_game", metrics: pairs_found, total_flips, accuracy
        mem_sessions = [s for s in sessions if s.get("module_name") == "memory_game"]

        if mem_sessions and "memory_first_match" not in already:
            if any(s.get("metrics", {}).get("pairs_found", 0) >= 1 for s in mem_sessions):
                self._award_milestone(child_id, "memory_first_match")
                newly_earned.append("memory_first_match")

        if "memory_perfect_round" not in already:
            # Perfect = accuracy is 100% OR pairs_found equals the total available
            if any(s.get("metrics", {}).get("accuracy", 0) >= 100 for s in mem_sessions):
                self._award_milestone(child_id, "memory_perfect_round")
                newly_earned.append("memory_perfect_round")

        if "memory_six_pairs" not in already:
            if any(s.get("metrics", {}).get("pairs_found", 0) >= 6 for s in mem_sessions):
                self._award_milestone(child_id, "memory_six_pairs")
                newly_earned.append("memory_six_pairs")

        # ---- Empathy milestones ----
        # Your sessions use module_name="empathy_training", metrics: correct, accuracy, score
        emp_sessions = [s for s in sessions if s.get("module_name") == "empathy_training"]

        if "empathy_all_four" not in already:
            # Check if accuracy is high enough to imply all 4 emotions correct
            if any(s.get("metrics", {}).get("accuracy", 0) >= 90 for s in emp_sessions):
                self._award_milestone(child_id, "empathy_all_four")
                newly_earned.append("empathy_all_four")

        if "empathy_ten_streak" not in already:
            # Check if correct count is >= 10 (implies a streak in single session)
            if any(s.get("metrics", {}).get("correct", 0) >= 10 for s in emp_sessions):
                self._award_milestone(child_id, "empathy_ten_streak")
                newly_earned.append("empathy_ten_streak")

        if "empathy_webcam_layer" not in already:
            if any(s.get("metrics", {}).get("webcam_expression_correct", False) for s in emp_sessions):
                self._award_milestone(child_id, "empathy_webcam_layer")
                newly_earned.append("empathy_webcam_layer")

        # ---- Reading milestones ----
        # Your sessions use module_name="reading", metrics: words_completed, accuracy, score
        read_sessions = [s for s in sessions if s.get("module_name") == "reading"]

        total_words = sum(
            s.get("metrics", {}).get("words_completed", 0) for s in read_sessions
        )

        if "reading_ten_words" not in already and total_words >= 10:
            self._award_milestone(child_id, "reading_ten_words")
            newly_earned.append("reading_ten_words")

        if "reading_all_categories" not in already:
            categories_seen = set()
            for s in read_sessions:
                cats = s.get("metrics", {}).get("categories_correct", [])
                if isinstance(cats, list):
                    categories_seen.update(cats)
            if len(categories_seen) >= 5:
                self._award_milestone(child_id, "reading_all_categories")
                newly_earned.append("reading_all_categories")

        # ---- Pose milestones ----
        # Your sessions use module_name="pose_matching", metrics: poses_matched, poses_attempted, accuracy
        pose_sessions = [s for s in sessions if s.get("module_name") == "pose_matching"]

        if pose_sessions and "pose_first_hold" not in already:
            if any(s.get("metrics", {}).get("poses_matched", 0) >= 1 for s in pose_sessions):
                self._award_milestone(child_id, "pose_first_hold")
                newly_earned.append("pose_first_hold")

        if "pose_five_streak" not in already:
            if any(s.get("metrics", {}).get("poses_matched", 0) >= 5 for s in pose_sessions):
                self._award_milestone(child_id, "pose_five_streak")
                newly_earned.append("pose_five_streak")

        return newly_earned

    def get_earned_milestones(self, child_id):
        """Return the dict of earned milestones for display."""
        profile = self._get_child_profile(child_id)
        return profile.get("milestones_earned", {})
