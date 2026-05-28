# Grab & Sort - Game Modes

## Overview
Grab & Sort supports two input modes with automatic fallback:

1. **Hand Tracking Mode** (requires cvzone)
2. **Mouse Mode** (always available)

## Current Status
🖱️ **Mouse Mode Active** (cvzone not installed)

## Mode Comparison

### Hand Tracking Mode 🤚
**Requirements:**
- Webcam
- `opencv-python` (installed ✓)
- `cvzone` (not installed ✗)

**Features:**
- Use hand gestures to grab objects
- Pinch fingers together to grab
- Point to move cursor
- Separate camera window shows hand tracking
- Visual feedback for pinch detection

**Controls:**
- 👆 Point index finger to move cursor
- 🤏 Pinch (bring index and middle finger together) to grab
- ✋ Release pinch to drop

### Mouse Mode 🖱️
**Requirements:**
- Mouse (always available ✓)

**Features:**
- Traditional click-and-drag interface
- Smooth drag-and-drop
- Visual hover effects
- No camera required

**Controls:**
- Move mouse to position cursor
- Click and hold to grab
- Release to drop

## Installation Instructions

### To Enable Hand Tracking:
```bash
pip install cvzone
```

After installation, the game will automatically use hand tracking mode on next launch.

### To Verify Installation:
```bash
python test_camera_debug.py
```

This will test:
- OpenCV installation
- cvzone installation
- Camera availability
- Hand detection

## Automatic Fallback
The launcher automatically detects available dependencies:

```
[Launcher] 🤚 Grab & Sort: Using hand tracking mode
```
or
```
[Launcher] 🖱️ Grab & Sort: Using mouse mode (hand tracking unavailable: ...)
```

## Troubleshooting

### Camera Not Opening
**Symptom**: Game launches but no camera window appears

**Solution**: cvzone is not installed. The game automatically falls back to mouse mode.

**To fix**: Install cvzone with `pip install cvzone`

### Camera Opens But No Hand Detection
**Possible causes:**
1. Hand not visible to camera
2. Poor lighting
3. Camera permissions not granted

**Solutions:**
- Ensure hand is clearly visible
- Improve lighting
- Check camera permissions in system settings

### Wrong Camera Index
If you have multiple cameras and the wrong one opens:

Edit `modules/grab_sort/grab_sort_game_handtracking.py`:
```python
# Change camera index from 0 to 1, 2, etc.
self.camera = cv2.VideoCapture(1)  # Try different numbers
```

## Performance Notes
- **Hand Tracking**: 30 FPS (camera processing overhead)
- **Mouse Mode**: 60 FPS (no camera processing)

## Game Metrics
Both modes return identical metrics:
- `objects_sorted`: Total objects placed
- `correct`: Correct placements
- `wrong_bins`: Incorrect placements
- `accuracy`: Percentage correct
- `avg_time`: Average time per round
- `rounds_completed`: Number of rounds finished
- `mode`: "hand_tracking" or "mouse"
