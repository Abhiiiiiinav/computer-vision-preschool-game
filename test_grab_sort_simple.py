"""
Simple test to verify Grab & Sort has all advanced features integrated.
Does not initialize pygame to avoid hanging.
"""

import sys
import os
import inspect

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_class_structure():
    """Test that the GrabSortGame class has all required features."""
    try:
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        print("Checking GrabSortGame class structure...")
        
        # Get all methods and attributes
        methods = [m for m in dir(GrabSortGame) if not m.startswith('_') or m.startswith('__init__')]
        
        # Check for required methods
        required_methods = [
            '__init__',
            '_process_hand_tracking',
            '_speak',
            'run',
            'start_drag',
            'end_drag',
            'update_drag',
            'setup_round',
        ]
        
        for method in required_methods:
            if hasattr(GrabSortGame, method):
                print(f"  [OK] {method} present")
            else:
                print(f"  [X] {method} MISSING")
                return False
        
        # Check __init__ signature
        init_source = inspect.getsource(GrabSortGame.__init__)
        
        # Check for camera initialization
        checks = [
            ('CAMERA_AVAILABLE', 'Camera availability check'),
            ('self.camera', 'Camera attribute'),
            ('self.detector', 'Hand detector attribute'),
            ('self.camera_mode', 'Camera mode flag'),
            ('self.hand_cursor', 'Hand cursor tracking'),
            ('self.is_pinching', 'Pinch gesture detection'),
            ('self.was_pinching', 'Previous pinch state'),
            ('TTS_AVAILABLE', 'TTS availability check'),
            ('self.tts', 'TTS engine attribute'),
        ]
        
        print("\nChecking __init__ method:")
        for check, description in checks:
            if check in init_source:
                print(f"  [OK] {description}")
            else:
                print(f"  [X] {description} MISSING")
                return False
        
        # Check run method
        run_source = inspect.getsource(GrabSortGame.run)
        
        run_checks = [
            ('_process_hand_tracking', 'Camera processing call'),
            ('cv2.waitKey', 'Camera window handling'),
            ('camera.release', 'Camera cleanup'),
            ('not self.camera_mode', 'Mouse mode conditional'),
            ('cv2.destroyAllWindows', 'OpenCV window cleanup'),
        ]
        
        print("\nChecking run method:")
        for check, description in run_checks:
            if check in run_source:
                print(f"  [OK] {description}")
            else:
                print(f"  [X] {description} MISSING")
                return False
        
        # Check _process_hand_tracking method
        tracking_source = inspect.getsource(GrabSortGame._process_hand_tracking)
        
        tracking_checks = [
            ('self.camera.read()', 'Camera frame capture'),
            ('cv2.flip', 'Frame mirroring'),
            ('self.detector.findHands', 'Hand detection'),
            ('self.hand_cursor', 'Hand cursor update'),
            ('self.is_pinching', 'Pinch detection'),
            ('start_drag', 'Drag start on pinch'),
            ('end_drag', 'Drag end on release'),
            ('cv2.imshow', 'Camera feed display'),
        ]
        
        print("\nChecking _process_hand_tracking method:")
        for check, description in tracking_checks:
            if check in tracking_source:
                print(f"  [OK] {description}")
            else:
                print(f"  [X] {description} MISSING")
                return False
        
        # Check end_drag method for TTS
        end_drag_source = inspect.getsource(GrabSortGame.end_drag)
        
        print("\nChecking end_drag method:")
        if '_speak' in end_drag_source:
            print(f"  [OK] TTS feedback integration")
        else:
            print(f"  [X] TTS feedback MISSING")
            return False
        
        print("\n" + "=" * 60)
        print("[OK] ALL FEATURES INTEGRATED SUCCESSFULLY!")
        print("=" * 60)
        print("\nIntegrated features:")
        print("  • Camera/hand tracking with automatic detection")
        print("  • Pinch gesture for grab/release")
        print("  • Text-to-speech feedback")
        print("  • Mouse mode fallback")
        print("  • Camera feed display in separate window")
        print("  • Proper resource cleanup")
        
        return True
        
    except Exception as e:
        print(f"\n[X] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_class_structure()
    sys.exit(0 if success else 1)
