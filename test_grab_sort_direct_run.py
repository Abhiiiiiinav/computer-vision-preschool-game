"""
Direct test to see what error occurs when running Grab & Sort.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Attempting to import grab_sort_game...")
    from modules.grab_sort.grab_sort_game import run
    print("[OK] Import successful")
    
    print("\nAttempting to run game...")
    metrics = run(child_id="test_child")
    
    print("\n[OK] Game completed successfully!")
    print(f"Metrics: {metrics}")
    
except Exception as e:
    print(f"\n[X] Error occurred: {e}")
    import traceback
    traceback.print_exc()
