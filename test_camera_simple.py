"""
Simple Camera Test
"""
import cv2
import sys

print("=" * 60)
print("SIMPLE CAMERA TEST")
print("=" * 60)

print("\n[1] Attempting to open camera...")
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("[X] Camera failed to open at index 0")
    print("\nTrying alternative indices...")
    
    for i in range(1, 5):
        print(f"  Trying index {i}...")
        test_cam = cv2.VideoCapture(i)
        if test_cam.isOpened():
            print(f"  [OK] Camera found at index {i}!")
            test_cam.release()
            sys.exit(0)
        test_cam.release()
    
    print("\n[X] No camera found on any index")
    print("\nPossible issues:")
    print("  1. No camera connected")
    print("  2. Camera in use by another application")
    print("  3. Camera permissions not granted")
    print("  4. Camera drivers not installed")
    sys.exit(1)

print("[OK] Camera opened successfully at index 0")

print("\n[2] Testing frame capture...")
ret, frame = camera.read()

if not ret:
    print("[X] Failed to read frame")
    camera.release()
    sys.exit(1)

print(f"[OK] Frame captured: {frame.shape}")

print("\n[3] Displaying camera feed...")
print("   Press 'q' to quit")

while True:
    ret, frame = camera.read()
    if not ret:
        break
    
    cv2.imshow("Camera Test", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()

print("\n[OK] Camera test complete")
print("=" * 60)
