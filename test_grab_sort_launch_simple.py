"""
Simple test to launch Grab & Sort and see any errors.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Importing grab_sort_game...")
    from modules.grab_sort.grab_sort_game import run, GrabSortGame
    print("Import successful")
    
    print("\nCreating game instance...")
    game = GrabSortGame(child_id="test_child")
    print("Game instance created")
    print(f"Camera mode: {game.camera_mode}")
    print(f"TTS available: {game.tts is not None}")
    
    print("\nGame is ready to run!")
    print("Note: Close the game window to see results")
    
except Exception as e:
    print(f"\nError occurred: {e}")
    import traceback
    traceback.print_exc()
