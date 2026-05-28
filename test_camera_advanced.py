"""
Advanced camera diagnostic - tries different backends and indices.
"""
import cv2
import sys

print("=" * 60)
print("Advanced Camera Diagnostic")
print("=" * 60)

# Test different camera backends
backends = [
    (cv2.CAP_DSHOW, "DirectShow (Windows)"),
    (cv2.CAP_MSMF, "Media Foundation (Windows)"),
    (cv2.CAP_ANY, "Auto-detect"),
]

print("\nTesting different camera backends...")
print("-" * 60)

working_config = None

for backend_id, backend_name in backends:
    print(f"\nTrying {backend_name} (backend {backend_id})...")
    
    for camera_index in range(3):  # Try indices 0, 1, 2
        try:
            camera = cv2.VideoCapture(camera_index, backend_id)
            
            if camera.isOpened():
                ret, frame = camera.read()
                if ret and frame is not None:
                    print(f"  SUCCESS - Camera {camera_index} works!")
                    print(f"    Frame shape: {frame.shape}")
                    print(f"    Backend: {backend_name}")
                    print(f"    Index: {camera_index}")
                    
                    if working_config is None:
                        working_config = (camera_index, backend_id, backend_name)
                    
                    camera.release()
                else:
                    print(f"  Camera {camera_index} opened but cannot read frames")
                    camera.release()
            else:
                print(f"  Camera {camera_index} - cannot open")
                
        except Exception as e:
            print(f"  Camera {camera_index} - error: {e}")

print("\n" + "=" * 60)

if working_config:
    index, backend, name = working_config
    print("SOLUTION FOUND!")
    print("=" * 60)
    print(f"Working configuration:")
    print(f"  Camera Index: {index}")
    print(f"  Backend: {name}")
    print(f"  Backend ID: {backend}")
    print("\nTo use this in your code:")
    print(f"  camera = cv2.VideoCapture({index}, {backend})")
    print("\nI will now update the game code to use this configuration...")
    
    # Save config to file
    with open("camera_config.txt", "w") as f:
        f.write(f"{index},{backend}")
    print("\nConfiguration saved to camera_config.txt")
    
else:
    print("NO WORKING CAMERA FOUND")
    print("=" * 60)
    print("Possible solutions:")
    print("1. Check Windows Camera app - does it work?")
    print("2. Check Device Manager - is camera enabled?")
    print("3. Check Privacy Settings - is camera access allowed?")
    print("4. Try closing all other applications")
    print("5. Restart your computer")

print("=" * 60)
