"""
QuestionEngine — Question Loading & Management
=================================================
Loads questions from JSON, randomizes order, tracks asked questions, evaluates answers.

Usage:
    from src.game.question_engine import QuestionEngine
    engine = QuestionEngine()
    engine.load_questions("animals", "easy")
    q = engine.get_next_question()
    correct = engine.check_answer(cell_id=1)
"""

import json
import random
import os
from typing import Optional, List, Dict, Any


class QuestionEngine:
    """Manages question loading, randomization, and answer evaluation.

    Args:
        questions_dir: Path to the directory containing question JSON files.
    """

    def __init__(self, questions_dir: str = "assets/questions"):
        self.questions_dir = questions_dir
        self._questions: List[Dict[str, Any]] = []
        self._current_index: int = -1
        self._asked: set = set()
        self._current_question: Optional[Dict[str, Any]] = None
        self._cell_mapping: Dict[int, int] = {}  # cell_id → option_index

    def load_questions(self, category: str = "all",
                       difficulty: Optional[str] = None,
                       shuffle: bool = True) -> int:
        """Load questions from JSON files.

        Args:
            category: Category name or "all" for all categories.
            difficulty: Filter by difficulty ("easy", "medium", "hard") or None for all.
            shuffle: Randomize question order.

        Returns:
            Number of questions loaded.
        """
        self._questions = []
        self._current_index = -1
        self._asked.clear()

        # Determine which files to load
        if category == "all":
            files = ["colors.json", "animals.json", "fruits.json", "vegetables.json"]
        else:
            files = [f"{category}.json"]

        for filename in files:
            filepath = os.path.join(self.questions_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._questions.extend(data)

        # Filter by difficulty
        if difficulty:
            self._questions = [
                q for q in self._questions
                if q.get("difficulty", "easy") == difficulty
            ]

        # Shuffle
        if shuffle:
            random.shuffle(self._questions)

        return len(self._questions)

    def get_next_question(self) -> Optional[Dict[str, Any]]:
        """Get the next question.

        Returns:
            Question dict or None if no more questions.
        """
        self._current_index += 1

        if self._current_index >= len(self._questions):
            return None

        self._current_question = self._questions[self._current_index]
        self._asked.add(self._current_question.get("id", self._current_index))

        return self._current_question

    def get_current_question(self) -> Optional[Dict[str, Any]]:
        """Get the current question without advancing."""
        return self._current_question

    def check_answer(self, selected_option: int) -> bool:
        """Check if the selected option is correct.

        Args:
            selected_option: Index of the selected option (0-based).

        Returns:
            True if correct.
        """
        if self._current_question is None:
            return False

        correct = self._current_question.get("correct_option", -1)
        return selected_option == correct

    def get_correct_option(self) -> int:
        """Get the correct option index for current question."""
        if self._current_question is None:
            return -1
        return self._current_question.get("correct_option", -1)

    def map_options_to_cells(self, grid_rows: int = 3,
                             grid_cols: int = 3) -> Dict[int, int]:
        """Map question options to grid cell IDs.

        Distributes options across the grid. Returns mapping of
        cell_id → option_index.

        Returns:
            Dict mapping cell IDs to option indices.
        """
        if self._current_question is None:
            return {}

        options = self._current_question.get("options", [])
        num_options = len(options)
        total_cells = grid_rows * grid_cols

        # Get random cell positions for options
        cell_ids = list(range(total_cells))
        random.shuffle(cell_ids)

        self._cell_mapping = {}
        for i, option_idx in enumerate(range(num_options)):
            if i < len(cell_ids):
                self._cell_mapping[cell_ids[i]] = option_idx

        return self._cell_mapping

    def check_cell_answer(self, cell_id: int) -> tuple:
        """Check answer based on grid cell ID.

        Args:
            cell_id: The grid cell that was hit.

        Returns:
            Tuple (is_correct, option_index) or (False, -1) if invalid cell.
        """
        if cell_id not in self._cell_mapping:
            return (False, -1)

        option_idx = self._cell_mapping[cell_id]
        is_correct = self.check_answer(option_idx)
        return (is_correct, option_idx)

    def get_progress(self) -> Dict[str, int]:
        """Get progress stats."""
        return {
            "current": self._current_index + 1,
            "total": len(self._questions),
            "remaining": max(0, len(self._questions) - self._current_index - 1),
            "asked": len(self._asked)
        }

    def has_more(self) -> bool:
        """Check if there are more questions."""
        return self._current_index + 1 < len(self._questions)

    def get_total(self) -> int:
        """Get total number of loaded questions."""
        return len(self._questions)

    def reset(self) -> None:
        """Reset to beginning (re-shuffle)."""
        self._current_index = -1
        self._asked.clear()
        self._current_question = None
        random.shuffle(self._questions)
