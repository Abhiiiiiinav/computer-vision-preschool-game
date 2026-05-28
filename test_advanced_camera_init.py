"""
Test Advanced Module Camera Initialization
"""
import sys

print("=" * 60)
print("TESTING ADVANCED MODULE CAMERA INIT")
print("=" * 60)

print("\n[1] Testing camera directly...")
try:
    import cv2
    camera = cv2.VideoCapture(0)
    if camera.isOpened():
        print("[OK] Camera opens successfully with cv2.VideoCapture(0)")
        ret, frame = camera.read()
        if ret:
            print(f"[OK] Frame captured: {frame.shape}")
        camera.release()
    else:
        print("[X] Camera failed to open")
except Exception as e:
    print(f"[X] Error: {e}")

print("\n[2] Testing advanced module import...")
try:
    from modules.grab_sort.grab_sort_advanced import GrabSortAdvanced
    print("[OK] GrabSortAdvanced class imported")
    
    print("\n[3] Testing class instantiation...")
    game = GrabSortAdvanced("test_child")
    print("[OK] Game instance created successfully")
    print(f"   Camera: {game.camera}")
    print(f"   Detector: {game.detector}")
    
    # Cleanup
    game.camera.release()
    print("\n[OK] All tests passed - advanced module works!")
    
except (ImportError, RuntimeError) as e:
    print(f"[X] Failed: {type(e).__name__}: {e}")
    print("\nThis means the fallback to mouse mode will work correctly.")

print("\n" + "=" * 60)
