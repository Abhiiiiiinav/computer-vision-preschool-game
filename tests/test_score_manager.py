"""
Unit Tests — ScoreManager
===========================
Tests scoring logic, streaks, time bonuses, stats, and session saving.
"""
import sys
import os
import pytest
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from game.score_manager import ScoreManager


class TestBasicScoring:
    """Core scoring mechanics."""

    def setup_method(self):
        self.scorer = ScoreManager(
            points_correct=10,
            streak_bonus=5,
            time_bonus_threshold=5.0,
            time_bonus_points=3
        )

    def test_initial_score_zero(self):
        assert self.scorer.get_score() == 0

    def test_correct_answer_awards_points(self):
        pts = self.scorer.add_correct()
        assert pts == 10
        assert self.scorer.get_score() == 10

    def test_incorrect_answer_no_points(self):
        self.scorer.add_incorrect()
        assert self.scorer.get_score() == 0

    def test_multiple_correct(self):
        self.scorer.add_correct()  # 10
        self.scorer.add_correct()  # 10 + 5 (streak)
        assert self.scorer.get_score() == 25


class TestStreaks:
    """Streak and bonus mechanics."""

    def setup_method(self):
        self.scorer = ScoreManager(
            points_correct=10, streak_bonus=5,
            time_bonus_threshold=5.0, time_bonus_points=3
        )

    def test_streak_increments(self):
        self.scorer.add_correct()
        assert self.scorer.get_streak() == 1
        self.scorer.add_correct()
        assert self.scorer.get_streak() == 2

    def test_streak_resets_on_incorrect(self):
        self.scorer.add_correct()
        self.scorer.add_correct()
        self.scorer.add_incorrect()
        assert self.scorer.get_streak() == 0

    def test_streak_bonus_calculation(self):
        self.scorer.add_correct()  # pts=10, streak=1
        pts = self.scorer.add_correct()  # pts=10+5=15, streak=2
        assert pts == 15

    def test_three_correct_streak(self):
        self.scorer.add_correct()    # 10 (streak 1)
        self.scorer.add_correct()    # 15 (streak 2)
        pts = self.scorer.add_correct()  # 10 + 5*2 = 20 (streak 3)
        assert pts == 20
        assert self.scorer.get_score() == 45  # 10+15+20


class TestTimeBonus:
    """Time bonus points."""

    def setup_method(self):
        self.scorer = ScoreManager(
            points_correct=10, streak_bonus=5,
            time_bonus_threshold=5.0, time_bonus_points=3
        )

    def test_fast_answer_gets_bonus(self):
        pts = self.scorer.add_correct(answer_time=2.0)
        assert pts == 13  # 10 + 3 (time bonus)

    def test_slow_answer_no_bonus(self):
        pts = self.scorer.add_correct(answer_time=8.0)
        assert pts == 10  # No time bonus

    def test_zero_time_no_bonus(self):
        """Edge case: 0.0 time should not get bonus (invalid)."""
        pts = self.scorer.add_correct(answer_time=0.0)
        assert pts == 10


class TestStats:
    """Statistics calculation."""

    def setup_method(self):
        self.scorer = ScoreManager()

    def test_initial_stats(self):
        stats = self.scorer.get_stats()
        assert stats["score"] == 0
        assert stats["correct"] == 0
        assert stats["incorrect"] == 0
        assert stats["total"] == 0

    def test_accuracy_calculation(self):
        self.scorer.add_correct()
        self.scorer.add_correct()
        self.scorer.add_incorrect()
        stats = self.scorer.get_stats()
        assert stats["accuracy"] == pytest.approx(66.7, abs=0.1)

    def test_max_streak_tracked(self):
        self.scorer.add_correct()
        self.scorer.add_correct()
        self.scorer.add_correct()  # max streak = 3
        self.scorer.add_incorrect()
        self.scorer.add_correct()
        stats = self.scorer.get_stats()
        assert stats["max_streak"] == 3


class TestSessionSaving:
    """Session save/load."""

    def test_save_session_creates_file(self):
        scorer = ScoreManager()
        scorer.add_correct(answer_time=2.0, question_id="q1")
        scorer.add_incorrect(answer_time=4.0, question_id="q2")

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = scorer.save_session(filepath=tmpdir, player_name="Test")
            assert os.path.exists(filepath)

    def test_reset_clears_everything(self):
        scorer = ScoreManager()
        scorer.add_correct()
        scorer.add_correct()
        scorer.reset()
        stats = scorer.get_stats()
        assert stats["score"] == 0
        assert stats["correct"] == 0
        assert stats["max_streak"] == 0
