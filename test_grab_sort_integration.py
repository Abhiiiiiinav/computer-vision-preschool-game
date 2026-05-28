"""
Test script to verify Grab & Sort integration with advanced features.
Tests that the game initializes properly with both mouse and camera modes.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_import():
    """Test that the module imports without errors."""
    try:
        from modules.grab_sort.grab_sort_game import GrabSortGame, run
        print("[OK] Module imports successfully")
        return True
    except Exception as e:
        print(f"[X] Import failed: {e}")
        return False

def test_initialization():
    """Test that the game initializes properly."""
    try:
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        # Create game instance
        game = GrabSortGame(child_id="test_child")
        
        # Check camera mode detection
        print(f"[OK] Game initialized")
        print(f"  - Camera mode: {game.camera_mode}")
        print(f"  - TTS available: {game.tts is not None}")
        
        # Check initial state
        assert game.state == GrabSortGame.STATE_READY
        assert game.round_number == 0
        assert game.correct == 0
        assert game.objects_sorted == 0
        
        print("[OK] Initial state correct")
        return True
        
    except Exception as e:
        print(f"[X] Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_features():
    """Test that advanced features are present."""
    try:
        from modules.grab_sort.grab_sort_game import GrabSortGame
        import inspect
        
        game = GrabSortGame(child_id="test_child")
        
        # Check for camera/hand tracking methods
        assert hasattr(game, '_process_hand_tracking'), "Missing _process_hand_tracking method"
        assert hasattr(game, 'camera_mode'), "Missing camera_mode attribute"
        assert hasattr(game, 'hand_cursor'), "Missing hand_cursor attribute"
        
        # Check for TTS method
        assert hasattr(game, '_speak'), "Missing _speak method"
        assert hasattr(game, 'tts'), "Missing tts attribute"
        
        # Check for hand tracking state
        assert hasattr(game, 'is_pinching'), "Missing is_pinching attribute"
        assert hasattr(game, 'was_pinching'), "Missing was_pinching attribute"
        
        print("[OK] All advanced features present")
        
        # Check run method signature
        run_method = game.run
        source = inspect.getsource(run_method)
        
        # Verify camera processing is in run loop
        assert '_process_hand_tracking' in source, "Camera processing not in run loop"
        assert 'cv2.waitKey' in source, "Camera window handling not in run loop"
        assert 'camera.release' in source, "Camera cleanup not in run loop"
        assert 'not self.camera_mode' in source, "Mouse mode check not in run loop"
        
        print("[OK] Run method properly integrated")
        return True
        
    except AssertionError as e:
        print(f"[X] Feature check failed: {e}")
        return False
    except Exception as e:
        print(f"[X] Feature test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Grab & Sort Integration Test")
    print("=" * 60)
    
    tests = [
        ("Import Test", test_import),
        ("Initialization Test", test_initialization),
        ("Features Test", test_features),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n{name}:")
        print("-" * 60)
        results.append(test_func())
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\n[OK] All tests passed! Integration complete.")
        return 0
    else:
        print(f"\n[X] {total - passed} test(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
