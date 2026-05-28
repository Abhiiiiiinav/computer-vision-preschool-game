"""Quick test: instantiate every game module and verify no crash."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
pygame.init()

modules_to_test = [
    ("GrabSort",     "modules.grab_sort.grab_sort_game",       "GrabSortGame"),
    ("MemoryGame",   "modules.memory_game.memory_game",        "MemoryGame"),
    ("EmpathyGame",  "modules.empathy_training.empathy_game",  "EmpathyGame"),
    ("ReadingGame",  "modules.reading.reading_game",           "ReadingGame"),
    ("WhosThatGame", "modules.whos_that.whos_that_game",       "WhosThatGame"),
    ("ShapeGame",    "modules.shape_matching.shape_game",      "ShapeGame"),
    ("PoseGame",     "modules.pose_matching.pose_game",        "PoseGame"),
]

results = {}
for name, mod_path, cls_name in modules_to_test:
    try:
        screen = pygame.display.set_mode((100, 100))
        mod = __import__(mod_path, fromlist=[cls_name])
        cls = getattr(mod, cls_name)
        game = cls("test_child")
        results[name] = "OK"
        # Clean up camera between modules
        try:
            from core.camera_manager import CameraManager
            CameraManager.reset_instance()
        except Exception:
            pass
    except Exception as e:
        results[name] = f"FAIL: {type(e).__name__}: {e}"

pygame.quit()

print("\n=== Module Instantiation Test Results ===")
passed = 0
for name, result in results.items():
    tag = "PASS" if result == "OK" else "FAIL"
    print(f"  [{tag}] {name}: {result}")
    if result == "OK":
        passed += 1

print(f"\nResult: {passed}/{len(results)} modules passed")
