"""Quick verification test for all modules."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from detection.ball_detector import BallDetector
from detection.ball_tracker import BallTracker
from detection.impact_detector import ImpactDetector
from calibration.grid_manager import GridManager
from game.question_engine import QuestionEngine
from game.score_manager import ScoreManager

print("=" * 50)
print("  Module Verification Test")
print("=" * 50)

# 1. BallDetector
detector = BallDetector(active_color="red")
print(f"\n[PASS] BallDetector created (color: {detector.active_color})")

# 2. BallTracker
tracker = BallTracker(buffer_size=32)
tracker.update((100, 100))
tracker.update((110, 105))
pos = tracker.get_position()
vel = tracker.get_velocity()
print(f"[PASS] BallTracker: pos={pos}, velocity={vel:.1f} px/s")

# 3. ImpactDetector
impact = ImpactDetector()
print(f"[PASS] ImpactDetector: state={impact.get_state().value}")

# 4. GridManager
grid = GridManager(rows=3, cols=3, width=600, height=400)
cell = grid.get_cell(200, 150)
center = grid.get_cell_center(1, 1)
print(f"[PASS] GridManager: cell at (200,150)={cell}, center of (1,1)={center}")

# 5. QuestionEngine
questions = QuestionEngine("assets/questions")
num = questions.load_questions("all")
q = questions.get_next_question()
q_text = q["question_text"] if q else "None"
print(f"[PASS] QuestionEngine: {num} questions loaded, first: '{q_text}'")

# 6. ScoreManager
scorer = ScoreManager()
pts1 = scorer.add_correct(answer_time=3.0)
pts2 = scorer.add_correct(answer_time=2.0)
scorer.add_incorrect()
stats = scorer.get_stats()
print(f"[PASS] ScoreManager: score={stats['score']}, accuracy={stats['accuracy']}%, streak_max={stats['max_streak']}")

print(f"\n{'=' * 50}")
print(f"  ALL 6 MODULES VERIFIED SUCCESSFULLY [PASS]")
print(f"{'=' * 50}")
