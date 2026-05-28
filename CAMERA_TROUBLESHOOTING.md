# Camera Troubleshooting Guide

## Current Status
The diagnostic test shows:
- ✓ OpenCV installed (version 4.13.0)
- ✓ cvzone installed
- ✗ Camera cannot be opened

## Steps to Fix Camera Access

### 1. Check if Camera is Connected
- For laptops: Built-in webcam should be present
- For desktops: Ensure USB webcam is plugged in
- Check Device Manager (Windows) to see if camera is detected

### 2. Close Other Applications Using Camera
Common applications that might be using the camera:
- Zoom, Teams, Skype
- OBS Studio
- Other video recording software
- Browser tabs with camera access

**Action**: Close all applications that might be using the camera, then try again.

### 3. Grant Camera Permissions (Windows)

**Windows 10/11:**
1. Open Settings → Privacy & Security → Camera
2. Enable "Let apps access your camera"
3. Enable "Let desktop apps access your camera"
4. Restart your computer

### 4. Test Camera with Windows Camera App
1. Press Windows key
2. Type "Camera"
3. Open the Camera app
4. If it works here, the camera is functional

### 5. Update Camera Drivers
1. Open Device Manager (Win + X → Device Manager)
2. Expand "Cameras" or "Imaging devices"
3. Right-click your camera → Update driver
4. Restart computer

### 6. Try Different Camera Index
Some systems have multiple cameras. Test with:

```python
# Test different camera indices
import cv2

for i in range(5):
    camera = cv2.VideoCapture(i)
    if camera.isOpened():
        print(f"Camera {i} works!")
        camera.release()
    else:
        print(f"Camera {i} not available")
```

## Verify Fix

After trying the above steps, run:
```bash
python test_camera_status.py
```

You should see:
```
3. Testing camera access...
   OK - Camera opened successfully
   OK - Frame captured: (720, 1280, 3)
```

## If Camera Still Doesn't Work

The game will work perfectly in **mouse mode**! The camera/hand tracking is an optional feature. You can:

1. **Use mouse mode** - Fully functional, just use your mouse to drag and drop
2. **Use a different computer** with a working camera
3. **Get an external USB webcam** if your built-in camera is broken

## Current Game Behavior

Right now, the game:
- ✓ Opens successfully
- ✓ Works with mouse input
- ✓ Loads questions from API
- ✓ Has TTS feedback
- ✗ Camera mode disabled (fallback to mouse)

**The game is fully functional with mouse mode!**
