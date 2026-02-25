"""
ScoreManager — Scoring & Session Tracking
============================================
Tracks points, streaks, time bonuses, and session history.

Usage:
    from src.game.score_manager import ScoreManager
    scorer = ScoreManager()
    scorer.add_correct(answer_time=3.5)
    print(scorer.get_score())
"""

import csv
import os
import time
from datetime import datetime
from typing import Dict, List, Optional


class ScoreManager:
    """Manages game scoring, streaks, and session statistics.

    Args:
        points_correct: Points per correct answer.
        streak_bonus: Extra points per consecutive correct.
        time_bonus_threshold: Seconds — faster earns bonus.
        time_bonus_points: Points for fast answer.
    """

    def __init__(
        self,
        points_correct: int = 10,
        streak_bonus: int = 5,
        time_bonus_threshold: float = 5.0,
        time_bonus_points: int = 3
    ):
        self.points_correct = points_correct
        self.streak_bonus = streak_bonus
        self.time_bonus_threshold = time_bonus_threshold
        self.time_bonus_points = time_bonus_points

        # State
        self._score: int = 0
        self._streak: int = 0
        self._max_streak: int = 0
        self._correct: int = 0
        self._incorrect: int = 0
        self._total_time: float = 0.0

        # History
        self._history: List[Dict] = []
        self._session_start: float = time.monotonic()

    def add_correct(self, answer_time: float = 0.0,
                    question_id: str = "") -> int:
        """Record a correct answer.

        Args:
            answer_time: Time taken to answer (seconds).
            question_id: Question identifier.

        Returns:
            Points earned for this answer.
        """
        points = self.points_correct
        self._streak += 1
        self._correct += 1

        # Streak bonus
        if self._streak > 1:
            points += self.streak_bonus * (self._streak - 1)

        # Time bonus
        if 0 < answer_time < self.time_bonus_threshold:
            points += self.time_bonus_points

        self._score += points
        self._max_streak = max(self._max_streak, self._streak)
        self._total_time += answer_time

        self._history.append({
            "question_id": question_id,
            "correct": True,
            "points": points,
            "answer_time": answer_time,
            "streak": self._streak,
            "total_score": self._score,
            "timestamp": time.monotonic() - self._session_start
        })

        return points

    def add_incorrect(self, answer_time: float = 0.0,
                      question_id: str = "") -> None:
        """Record an incorrect answer."""
        self._streak = 0
        self._incorrect += 1
        self._total_time += answer_time

        self._history.append({
            "question_id": question_id,
            "correct": False,
            "points": 0,
            "answer_time": answer_time,
            "streak": 0,
            "total_score": self._score,
            "timestamp": time.monotonic() - self._session_start
        })

    def get_score(self) -> int:
        """Get current total score."""
        return self._score

    def get_streak(self) -> int:
        """Get current streak."""
        return self._streak

    def get_stats(self) -> Dict:
        """Get comprehensive session statistics."""
        total = self._correct + self._incorrect
        accuracy = (self._correct / total * 100) if total > 0 else 0.0
        avg_time = (self._total_time / total) if total > 0 else 0.0

        return {
            "score": self._score,
            "correct": self._correct,
            "incorrect": self._incorrect,
            "total": total,
            "accuracy": round(accuracy, 1),
            "streak": self._streak,
            "max_streak": self._max_streak,
            "avg_answer_time": round(avg_time, 2),
            "session_duration": round(time.monotonic() - self._session_start, 1)
        }

    def save_session(self, filepath: str = "logs/",
                     player_name: str = "Player") -> str:
        """Save session history to CSV.

        Args:
            filepath: Directory to save log.
            player_name: Player name for the log.

        Returns:
            Path to saved file.
        """
        os.makedirs(filepath, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(filepath, f"session_{player_name}_{timestamp}.csv")

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "question_id", "correct", "points", "answer_time",
                "streak", "total_score", "timestamp"
            ])
            writer.writeheader()
            writer.writerows(self._history)

        # Also save summary
        stats = self.get_stats()
        summary_file = os.path.join(filepath, f"summary_{player_name}_{timestamp}.txt")
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"Session Summary — {player_name}\n")
            f.write(f"{'=' * 40}\n")
            for key, value in stats.items():
                f.write(f"{key}: {value}\n")

        return filename

    def reset(self) -> None:
        """Reset scores for new session."""
        self._score = 0
        self._streak = 0
        self._max_streak = 0
        self._correct = 0
        self._incorrect = 0
        self._total_time = 0.0
        self._history.clear()
        self._session_start = time.monotonic()
