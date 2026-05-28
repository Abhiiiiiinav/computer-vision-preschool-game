# generate_demo_data.py
"""
Demo Data Generator
=====================
Generates realistic session data for 3 children across 5 modules.
Creates 14 sessions per child per module (2 weeks of daily play).

Run once:
    python generate_demo_data.py

This produces data in the EXACT format your SessionLogger writes,
so the velocity dashboard, milestone checker, and difficulty chart
all work seamlessly.
"""

import json
import os
import random
import time
import uuid
from datetime import datetime, timedelta

# Resolve project root
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SESSIONS_DIR = os.path.join(PROJECT_ROOT, "data", "sessions")
os.makedirs(SESSIONS_DIR, exist_ok=True)

children = [
    {"id": "aanya_age6",  "skill": 0.85},  # high ability
    {"id": "rohan_age4",  "skill": 0.55},  # average ability
    {"id": "priya_age5",  "skill": 0.70},  # above average
]

# Use your actual module names
modules = ["grab_sort", "memory_game", "pose_matching", "empathy_training", "reading"]

base_date = datetime(2025, 3, 1)

for child in children:
    skill = child["skill"]
    for session_num in range(14):      # 14 sessions = 2 weeks
        # Skill improves slightly each session
        current_skill = min(0.97, skill + session_num * 0.012)
        session_date = base_date + timedelta(days=session_num)

        for module_name in modules:
            metrics = {}
            session_id = str(uuid.uuid4())

            if module_name == "grab_sort":
                correct = int(random.gauss(current_skill * 9, 1.2))
                correct = max(0, min(9, correct))
                wrong = max(0, int(random.gauss(3 * (1 - current_skill), 0.8)))
                total = correct + wrong
                acc = round(correct / max(1, total) * 100, 1)
                metrics = {
                    "objects_sorted": total,
                    "correct":        correct,
                    "wrong_bins":     wrong,
                    "accuracy":       acc,
                    "avg_time":       round(random.uniform(3, 12), 1),
                    "rounds_completed": random.randint(3, 10),
                    "mode":           "mouse",
                    "hard_sort_completed": current_skill > 0.85,
                }

            elif module_name == "memory_game":
                pairs = int(random.gauss(current_skill * 8, 1))
                pairs = max(2, min(8, pairs))
                flips = pairs * 2 + max(0, int(random.gauss(4 * (1 - current_skill), 1)))
                acc = round(pairs / max(1, 8) * 100, 1)
                metrics = {
                    "score":            pairs * 30,
                    "pairs_found":      pairs,
                    "total_flips":      flips,
                    "levels_completed": min(3, pairs // 2),
                    "accuracy":         acc,
                    "duration_seconds": round(random.uniform(15, 120), 1),
                }

            elif module_name == "pose_matching":
                matched = int(random.gauss(current_skill * 8, 1.2))
                matched = max(0, min(8, matched))
                attempted = 8
                acc = round(matched / max(1, attempted) * 100, 1)
                metrics = {
                    "poses_attempted": attempted,
                    "poses_matched":   matched,
                    "avg_similarity":  round(current_skill * 0.85 + random.uniform(-0.1, 0.1), 2),
                    "best_similarity": round(min(1.0, current_skill * 0.95 + random.uniform(0, 0.1)), 2),
                    "accuracy":        acc,
                    "mode":            "quiz",
                }

            elif module_name == "empathy_training":
                correct = int(random.gauss(current_skill * 10, 1.5))
                correct = max(0, min(10, correct))
                total   = 10
                acc     = round(correct / max(1, total) * 100, 1)
                metrics = {
                    "score":               correct * 10 + random.randint(0, 20),
                    "scenarios_completed": total,
                    "correct":            correct,
                    "accuracy":           acc,
                    "duration_seconds":   round(random.uniform(60, 180), 1),
                }

            elif module_name == "reading":
                words = int(random.gauss(current_skill * 8, 1.2))
                words = max(0, min(10, words))
                total_attempts = words + max(0, int(random.gauss(3 * (1 - current_skill), 1)))
                acc = round(words / max(1, total_attempts) * 100, 1)
                cats = random.sample(
                    ["animals", "colours", "food", "body", "actions"],
                    k=min(5, int(words / 2) + 1)
                )
                metrics = {
                    "score":               words * 25,
                    "words_completed":     words,
                    "total_attempts":      total_attempts,
                    "mistakes":            max(0, total_attempts - words),
                    "accuracy":            acc,
                    "duration_seconds":    round(random.uniform(60, 200), 1),
                    "categories_correct":  cats,
                }

            # Build session record in YOUR EXACT FORMAT
            duration = metrics.get("duration_seconds", random.uniform(30, 300))
            record = {
                "session_id":       session_id,
                "child_id":         child["id"],
                "module_name":      module_name,
                "date":             session_date.isoformat(),
                "duration_seconds": round(duration, 2),
                "metrics":          metrics,
            }

            # Filename matches your SessionLogger format
            timestamp_str = session_date.strftime("%Y%m%d_%H%M%S")
            short_id = session_id[:8]
            fname = f"session_{module_name}_{child['id']}_{timestamp_str}_{short_id}.json"
            filepath = os.path.join(SESSIONS_DIR, fname)

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2, ensure_ascii=False)

print(f"\n{'='*60}")
print(f"  Demo data generated successfully!")
print(f"  3 children x 5 modules x 14 sessions = 210 session files")
print(f"  Saved to: {SESSIONS_DIR}")
print(f"{'='*60}")
print(f"\nNext steps:")
print(f"  python analytics/velocity_dashboard.py")
print(f"  python analytics/milestone_map.py")
print(f"  python analytics/difficulty_chart.py")
