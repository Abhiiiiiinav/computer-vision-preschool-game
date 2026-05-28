"""
Question Manager
=================
CRUD operations for question JSON files in assets/questions/
and module data JSON files in assets/data/.
Supports adding, updating, and deleting items across all categories.
"""

import os
import json
from typing import List, Dict, Optional


# Path to directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS_DIR = os.path.join(BASE_DIR, "assets", "questions")
DATA_DIR = os.path.join(BASE_DIR, "assets", "data")

# Category → file mapping and display info
# "dir" indicates which base directory the file lives in:
#   "questions" → assets/questions/
#   "data"      → assets/data/
CATEGORY_INFO = {
    # ─── Ball Tracking Question Categories ───────────────
    "colors": {
        "file": "colors.json", "dir": "questions",
        "prefix": "CLR", "icon": "🎨", "label": "Colors",
        "group": "Ball Tracking",
        "fields": ["question_text", "options", "correct_option", "difficulty"],
    },
    "animals": {
        "file": "animals.json", "dir": "questions",
        "prefix": "ANI", "icon": "🐾", "label": "Animals",
        "group": "Ball Tracking",
        "fields": ["question_text", "options", "correct_option", "difficulty"],
    },
    "fruits": {
        "file": "fruits.json", "dir": "questions",
        "prefix": "FRT", "icon": "🍎", "label": "Fruits",
        "group": "Ball Tracking",
        "fields": ["question_text", "options", "correct_option", "difficulty"],
    },
    "vegetables": {
        "file": "vegetables.json", "dir": "questions",
        "prefix": "VEG", "icon": "🥕", "label": "Vegetables",
        "group": "Ball Tracking",
        "fields": ["question_text", "options", "correct_option", "difficulty"],
    },
    # ─── Module Data Categories ──────────────────────────
    "empathy_scenarios": {
        "file": "empathy_scenarios.json", "dir": "data",
        "prefix": "EMP", "icon": "💛", "label": "Empathy Scenarios",
        "group": "Empathy Training",
        "fields": ["story", "correct_emotion", "explanation"],
    },
    "reading_words": {
        "file": "reading_words.json", "dir": "data",
        "prefix": "RD", "icon": "📖", "label": "Reading Words",
        "group": "Reading",
        "fields": ["word", "hint", "category", "difficulty"],
    },
    "memory_cards": {
        "file": "memory_cards.json", "dir": "data",
        "prefix": "MC", "icon": "🧠", "label": "Memory Cards",
        "group": "Memory Game",
        "fields": ["emoji", "name", "color"],
    },
    "whos_that_riddles": {
        "file": "whos_that_riddles.json", "dir": "data",
        "prefix": "WT", "icon": "🔍", "label": "Who's That Riddles",
        "group": "Who's That?",
        "fields": ["answer", "emoji", "clues", "options"],
    },
}


class QuestionManager:
    """Manages CRUD operations on JSON files for all categories."""

    def __init__(self, questions_dir: str = QUESTIONS_DIR, data_dir: str = DATA_DIR):
        self.questions_dir = questions_dir
        self.data_dir = data_dir

    def _get_filepath(self, category: str) -> str:
        """Resolve absolute filepath for a category."""
        info = CATEGORY_INFO[category]
        base = self.questions_dir if info["dir"] == "questions" else self.data_dir
        return os.path.join(base, info["file"])

    def get_categories(self) -> List[Dict]:
        """Get all available categories with metadata."""
        categories = []
        for name, info in CATEGORY_INFO.items():
            filepath = self._get_filepath(name)
            count = 0
            if os.path.exists(filepath):
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        items = json.load(f)
                    count = len(items)
                except (json.JSONDecodeError, FileNotFoundError):
                    pass

            categories.append({
                "name": name,
                "label": info["label"],
                "icon": info["icon"],
                "file": info["file"],
                "group": info.get("group", ""),
                "count": count,
                "fields": info["fields"],
            })
        return categories

    def get_questions(self, category: str) -> List[Dict]:
        """Load all items for a category.

        Works for both question categories and module data categories.
        """
        if category not in CATEGORY_INFO:
            return []

        filepath = self._get_filepath(category)
        if not os.path.exists(filepath):
            return []

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    # Alias for clarity
    get_items = get_questions

    def add_question(self, category: str, question_text: str,
                     options: List[Dict], correct_option: int,
                     difficulty: str = "easy") -> Optional[str]:
        """Add a new question (ball tracking categories only)."""
        if category not in CATEGORY_INFO:
            return None
        if not question_text or not options or len(options) < 2:
            return None
        if correct_option < 0 or correct_option >= len(options):
            return None

        questions = self.get_questions(category)
        new_id = self._generate_id(category, questions)

        new_question = {
            "id": new_id,
            "category": category,
            "difficulty": difficulty,
            "question_text": question_text,
            "question_image": None,
            "options": options,
            "correct_option": correct_option,
        }

        questions.append(new_question)
        self._save(category, questions)
        return new_id

    def add_item(self, category: str, data: Dict) -> Optional[str]:
        """Add a new item to any category (generic).

        Args:
            category: Category name
            data: Dictionary with the item fields (excluding 'id')

        Returns:
            The new item's ID, or None on failure
        """
        if category not in CATEGORY_INFO:
            return None

        items = self.get_questions(category)
        new_id = self._generate_id(category, items)
        data["id"] = new_id
        items.append(data)
        self._save(category, items)
        return new_id

    def update_question(self, category: str, question_id: str,
                        updates: Dict) -> bool:
        """Update an existing item's fields."""
        questions = self.get_questions(category)

        for i, q in enumerate(questions):
            if q.get("id") == question_id:
                for key, value in updates.items():
                    if key != "id":  # never overwrite ID
                        questions[i][key] = value

                self._save(category, questions)
                return True

        return False

    # Alias
    update_item = update_question

    def delete_question(self, category: str, question_id: str) -> bool:
        """Delete an item by ID."""
        questions = self.get_questions(category)
        original_count = len(questions)
        questions = [q for q in questions if q.get("id") != question_id]

        if len(questions) < original_count:
            self._save(category, questions)
            return True
        return False

    # Alias
    delete_item = delete_question

    def _generate_id(self, category: str, items: List[Dict]) -> str:
        """Generate the next sequential ID for a category."""
        prefix = CATEGORY_INFO[category]["prefix"]

        max_num = 0
        for q in items:
            qid = q.get("id", "")
            if qid.startswith(prefix + "-"):
                try:
                    num = int(qid.split("-")[1])
                    max_num = max(max_num, num)
                except (ValueError, IndexError):
                    pass

        return f"{prefix}-{max_num + 1:03d}"

    def _save(self, category: str, items: List[Dict]):
        """Save items list to the category's JSON file."""
        if category not in CATEGORY_INFO:
            return

        filepath = self._get_filepath(category)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=4, ensure_ascii=False)

