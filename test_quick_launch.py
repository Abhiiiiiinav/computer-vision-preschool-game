"""
Quick test - just import and check if it works.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Test 1: Import check")
try:
    from modules.grab_sort import grab_sort_game
    print("OK - Module imported")
except Exception as e:
    print(f"FAIL - Import error: {e}")
    sys.exit(1)

print("\nTest 2: Check run function exists")
if hasattr(grab_sort_game, 'run'):
    print("OK - run function exists")
else:
    print("FAIL - run function missing")
    sys.exit(1)

print("\nTest 3: Check GrabSortGame class exists")
if hasattr(grab_sort_game, 'GrabSortGame'):
    print("OK - GrabSortGame class exists")
else:
    print("FAIL - GrabSortGame class missing")
    sys.exit(1)

print("\nAll checks passed!")
print("\nTo actually run the game, use: python main.py")
print("Then select a child and click 'Grab & Sort'")
