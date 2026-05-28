# Setup Virtual Camera for Testing

If you don't have a physical camera but want to test camera features, you can use a virtual camera.

## Option 1: OBS Virtual Camera (Recommended)

1. Download OBS Studio: https://obsproject.com/
2. Install OBS Studio
3. Open OBS Studio
4. Go to Tools → VirtualCam → Start
5. This creates a virtual camera that OpenCV can access

## Option 2: Use Video File as Camera

Create a test script that uses a video file instead of camera:

```python
import cv2

# Use a video file instead of camera
video_path = "test_video.mp4"  # Replace with your video file
camera = cv2.VideoCapture(video_path)

if camera.isOpened():
    print("Video file opened successfully!")
else:
    print("Cannot open video file")
```

## Option 3: ManyCam or Similar Software

1. Download ManyCam: https://manycam.com/
2. Install and run ManyCam
3. It creates a virtual webcam device
4. Your game will detect it as a regular camera

## After Setup

Run the diagnostic again:
```bash
python test_camera_status.py
```

The camera should now be detected!
