"""
Test if camera initializes with the ball tracking technique.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing camera initialization with ball tracking technique...")
print("=" * 60)

try:
    from modules.grab_sort.grab_sort_game import GrabSortGame
    
    print("\nCreating game instance...")
    game = GrabSortGame(child_id="test_child")
    
    print("\n" + "=" * 60)
    print("RESULTS:")
    print("=" * 60)
    print(f"Camera mode enabled: {game.camera_mode}")
    print(f"Camera object: {game.camera}")
    print(f"Hand detector: {game.detector}")
    print(f"TTS available: {game.tts is not None}")
    
    if game.camera_mode:
        print("\nSUCCESS - Camera mode is enabled!")
        print("The game will use hand tracking for input.")
    else:
        print("\nINFO - Mouse mode active")
        print("Camera could not be initialized, using mouse input.")
    
    print("=" * 60)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
