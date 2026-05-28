"""
Camera Debug Script - Test camera initialization
"""

import sys

print("=" * 60)
print("CAMERA DEBUG TEST")
print("=" * 60)

# Test 1: Check if opencv is installed
print("\n[1] Checking OpenCV installation...")
try:
    import cv2
    print(f"[OK] OpenCV installed: version {cv2.__version__}")
    CV2_AVAILABLE = True
except ImportError as e:
    print(f"[X] OpenCV NOT installed: {e}")
    CV2_AVAILABLE = False
    sys.exit(1)

# Test 2: Check if cvzone is installed
print("\n[2] Checking cvzone installation...")
try:
    import cvzone
    from cvzone.HandTrackingModule import HandDetector
    print("[OK] cvzone installed")
    CVZONE_AVAILABLE = True
except ImportError as e:
    print(f"[X] cvzone NOT installed: {e}")
    CVZONE_AVAILABLE = False
    sys.exit(1)

# Test 3: Try to open camera
print("\n[3] Attempting to open camera...")
try:
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("[X] Camera failed to open")
        print("   Possible reasons:")
        print("   - No camera connected")
        print("   - Camera in use by another application")
        print("   - Camera permissions not granted")
        print("   - Wrong camera index (try 1, 2, etc.)")
        
        # Try alternative camera indices
        print("\n   Trying alternative camera indices...")
        for i in range(1, 4):
            print(f"   Testing camera index {i}...")
            test_cam = cv2.VideoCapture(i)
            if test_cam.isOpened():
                print(f"   [OK] Camera found at index {i}!")
                test_cam.release()
                break
            test_cam.release()
        
        camera.release()
        sys.exit(1)
    
    print("[OK] Camera opened successfully")
    
    # Test 4: Try to read a frame
    print("\n[4] Testing frame capture...")
    ret, frame = camera.read()
    
    if not ret:
        print("[X] Failed to read frame from camera")
        camera.release()
        sys.exit(1)
    
    print(f"[OK] Frame captured successfully: {frame.shape}")
    
    # Test 5: Set camera resolution
    print("\n[5] Setting camera resolution...")
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    actual_width = camera.get(cv2.CAP_PROP_FRAME_WIDTH)
    actual_height = camera.get(cv2.CAP_PROP_FRAME_HEIGHT)
    print(f"[OK] Camera resolution set to: {int(actual_width)}x{int(actual_height)}")
    
    # Test 6: Initialize hand detector
    print("\n[6] Initializing hand detector...")
    detector = HandDetector(detectionCon=0.8, maxHands=1)
    print("[OK] Hand detector initialized")
    
    # Test 7: Test hand detection on a frame
    print("\n[7] Testing hand detection...")
    ret, frame = camera.read()
    if ret:
        frame = cv2.flip(frame, 1)
        hands, frame = detector.findHands(frame, flipType=False)
        print(f"[OK] Hand detection working (hands detected: {len(hands) if hands else 0})")
    
    # Test 8: Test OpenCV window display
    print("\n[8] Testing OpenCV window display...")
    cv2.imshow("Camera Test", frame)
    print("[OK] OpenCV window created")
    print("   Press any key in the OpenCV window to close...")
    cv2.waitKey(2000)  # Wait 2 seconds
    cv2.destroyAllWindows()
    print("[OK] OpenCV window closed")
    
    # Cleanup
    camera.release()
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED [OK]")
    print("Camera is working correctly!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n[X] ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
