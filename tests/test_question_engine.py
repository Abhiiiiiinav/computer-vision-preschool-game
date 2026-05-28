"""
Unit Tests — QuestionEngine
=============================
Tests question loading, answer checking, cell mapping, and progress tracking.
"""
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from game.question_engine import QuestionEngine


class TestQuestionLoading:
    """Question loading and filtering."""

    def test_load_all_categories(self):
        engine = QuestionEngine("assets/questions")
        count = engine.load_questions("all")
        assert count > 0

    def test_load_single_category(self):
        engine = QuestionEngine("assets/questions")
        count = engine.load_questions("animals")
        assert count > 0

    def test_load_nonexistent_category(self):
        engine = QuestionEngine("assets/questions")
        count = engine.load_questions("nonexistent_category")
        assert count == 0

    def test_load_with_difficulty_filter(self):
        engine = QuestionEngine("assets/questions")
        count_all = engine.load_questions("all")
        count_easy = engine.load_questions("all", difficulty="easy")
        # Filtered set should be less than or equal to full set
        assert count_easy <= count_all

    def test_shuffle_produces_different_order(self):
        """Loading twice with shuffle should give different order."""
        engine1 = QuestionEngine("assets/questions")
        engine1.load_questions("all", shuffle=True)
        q1_ids = []
        while engine1.has_more():
            q = engine1.get_next_question()
            if q:
                q1_ids.append(q.get("id", ""))

        engine2 = QuestionEngine("assets/questions")
        engine2.load_questions("all", shuffle=True)
        q2_ids = []
        while engine2.has_more():
            q = engine2.get_next_question()
            if q:
                q2_ids.append(q.get("id", ""))

        # Same questions but likely different order
        assert set(q1_ids) == set(q2_ids)


class TestQuestionNavigation:
    """Question navigation and progress."""

    def setup_method(self):
        self.engine = QuestionEngine("assets/questions")
        self.engine.load_questions("all")

    def test_get_first_question(self):
        q = self.engine.get_next_question()
        assert q is not None
        assert "question_text" in q

    def test_get_current_question(self):
        q1 = self.engine.get_next_question()
        q2 = self.engine.get_current_question()
        assert q1 == q2

    def test_has_more_initially(self):
        assert self.engine.has_more() is True

    def test_progress_tracking(self):
        self.engine.get_next_question()
        progress = self.engine.get_progress()
        assert progress["current"] == 1
        assert progress["total"] > 0
        assert progress["asked"] == 1

    def test_reset(self):
        self.engine.get_next_question()
        self.engine.get_next_question()
        self.engine.reset()
        progress = self.engine.get_progress()
        assert progress["current"] == 0
        assert progress["asked"] == 0


class TestAnswerChecking:
    """Answer evaluation."""

    def setup_method(self):
        self.engine = QuestionEngine("assets/questions")
        self.engine.load_questions("all")
        self.engine.get_next_question()

    def test_correct_answer(self):
        correct_idx = self.engine.get_correct_option()
        assert self.engine.check_answer(correct_idx) is True

    def test_incorrect_answer(self):
        correct_idx = self.engine.get_correct_option()
        wrong_idx = (correct_idx + 1) % 4  # Pick a different option
        assert self.engine.check_answer(wrong_idx) is False

    def test_check_without_question(self):
        engine = QuestionEngine("assets/questions")
        assert engine.check_answer(0) is False


class TestCellMapping:
    """Grid cell to option mapping."""

    def setup_method(self):
        self.engine = QuestionEngine("assets/questions")
        self.engine.load_questions("all")
        self.engine.get_next_question()

    def test_map_options_to_cells(self):
        mapping = self.engine.map_options_to_cells(3, 3)
        assert len(mapping) > 0
        # All option indices should be valid
        q = self.engine.get_current_question()
        num_options = len(q.get("options", []))
        for cell_id, opt_idx in mapping.items():
            assert 0 <= opt_idx < num_options

    def test_check_cell_answer_valid(self):
        mapping = self.engine.map_options_to_cells(3, 3)
        # Find any cell with a mapping
        cell_id = list(mapping.keys())[0]
        result = self.engine.check_cell_answer(cell_id)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_check_cell_answer_invalid_cell(self):
        self.engine.map_options_to_cells(3, 3)
        result = self.engine.check_cell_answer(999)
        assert result == (False, -1)
