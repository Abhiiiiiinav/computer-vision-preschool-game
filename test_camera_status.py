"""
Test camera availability and initialization.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("Camera Diagnostic Test")
print("=" * 60)

# Test 1: Check if cv2 is available
print("\n1. Checking OpenCV availability...")
try:
    import cv2
    print("   OK - OpenCV is installed")
    print(f"   Version: {cv2.__version__}")
except ImportError as e:
    print(f"   FAIL - OpenCV not available: {e}")
    sys.exit(1)

# Test 2: Check if cvzone is available
print("\n2. Checking cvzone availability...")
try:
    from cvzone.HandTrackingModule import HandDetector
    print("   OK - cvzone HandTrackingModule is available")
except ImportError as e:
    print(f"   FAIL - cvzone not available: {e}")
    print("   Install with: pip install cvzone")
    sys.exit(1)

# Test 3: Try to open camera
print("\n3. Testing camera access...")
try:
    camera = cv2.VideoCapture(0)
    if camera.isOpened():
        print("   OK - Camera opened successfully")
        ret, frame = camera.read()
        if ret:
            print(f"   OK - Frame captured: {frame.shape}")
        else:
            print("   WARNING - Camera opened but cannot read frames")
        camera.release()
    else:
        print("   FAIL - Camera exists but cannot be opened")
        print("   Possible causes:")
        print("   - Camera is being used by another application")
        print("   - Camera permissions not granted")
        print("   - No camera connected")
except Exception as e:
    print(f"   FAIL - Camera error: {e}")

# Test 4: Check what the game sees
print("\n4. Checking game module camera detection...")
try:
    from modules.grab_sort.grab_sort_game import CAMERA_AVAILABLE, GrabSortGame
    print(f"   CAMERA_AVAILABLE flag: {CAMERA_AVAILABLE}")
    
    if CAMERA_AVAILABLE:
        print("\n5. Creating game instance...")
        game = GrabSortGame(child_id="test")
        print(f"   Game camera_mode: {game.camera_mode}")
        print(f"   Game camera object: {game.camera}")
        print(f"   Game detector object: {game.detector}")
        
        if game.camera_mode:
            print("\n   SUCCESS - Camera mode is enabled in the game!")
        else:
            print("\n   INFO - Camera mode is disabled (fallback to mouse mode)")
            print("   This is normal if no camera is available")
    else:
        print("   INFO - CAMERA_AVAILABLE is False")
        print("   Camera libraries may not be properly installed")
        
except Exception as e:
    print(f"   ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Diagnostic Complete")
print("=" * 60)
