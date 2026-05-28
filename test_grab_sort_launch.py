"""
Test script to simulate launching Grab & Sort from the launcher
"""

import sys
import time

print("=" * 60)
print("Testing Grab & Sort Launch")
print("=" * 60)

# Simulate launcher environment
module_name = "grab_sort"
child_id = "test_child_123"

print(f"\n[Test] Starting module: {module_name}")
print(f"[Test] Child ID: {child_id}")

start_time = time.time()
metrics = {}

try:
    # Try hand tracking first, fallback to mouse
    print("\n[Test] Attempting to import hand tracking version...")
    try:
        from modules.grab_sort.grab_sort_game_handtracking import run as run_module
        print("[Test] [OK] Hand tracking version imported")
        print("[Test] [HAND] Using hand tracking mode")
        mode = "hand_tracking"
    except ImportError as e:
        print(f"[Test] [X] Hand tracking import failed: {e}")
        print("[Test] Attempting to import mouse version...")
        from modules.grab_sort.grab_sort_game import run as run_module
        print("[Test] [OK] Mouse version imported")
        print("[Test] [MOUSE] Using mouse mode")
        mode = "mouse"
    
    print(f"\n[Test] Calling run('{child_id}')...")
    print("[Test] Game window should open now...")
    print("[Test] Play the game or press ESC to exit")
    print("=" * 60)
    
    metrics = run_module(child_id) or {}
    
    print("\n" + "=" * 60)
    print("[Test] Game completed!")
    print(f"[Test] Mode used: {mode}")
    print(f"[Test] Metrics returned: {metrics}")
    
except ImportError as e:
    print(f"\n[Test] [X] Import Error: {e}")
    print("[Test] Module not found or dependencies missing")
    sys.exit(1)
    
except Exception as e:
    print(f"\n[Test] [X] Runtime Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Calculate duration
duration = time.time() - start_time

print(f"\n[Test] Duration: {duration:.2f} seconds")
print("=" * 60)
print("Test Complete!")
print("=" * 60)
