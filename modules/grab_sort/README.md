# Grab & Sort Module

Educational drag-and-drop classification game for kindergarten children (ages 4-6).

## Overview

Children sort objects into category bins by dragging them. The game has 10 rounds with rotating categories: colors, animals/plants, shapes, and food groups.

## Two Versions Available

### 1. Mouse Version (Default)
**File:** `grab_sort_game.py`

- Uses traditional mouse click-and-drag
- Works on any system with Pygame
- No additional dependencies
- 60 FPS smooth gameplay

**Usage:**
```python
from modules.grab_sort.grab_sort_game import run
metrics = run(child_id="child_001")
```

### 2. Hand Tracking Version
**File:** `grab_sort_game_handtracking.py`

- Uses OpenCV and cvzone for hand gesture recognition
- Camera-based interaction (no mouse needed!)
- Pinch gesture to grab objects
- More engaging for young children
- 30 FPS (camera processing)

**Usage:**
```python
from modules.grab_sort.grab_sort_game_handtracking import run
metrics = run(child_id="child_001")
```

## Hand Tracking Setup

### Requirements

Install additional dependencies:

```bash
pip install opencv-python
pip install cvzone
pip install mediapipe
```

### How It Works

1. **Camera Detection**: Game initializes webcam at 1280x720
2. **Hand Tracking**: Uses MediaPipe to detect hand landmarks
3. **Cursor Control**: Index finger tip controls the cursor
4. **Pinch Gesture**: Bring index finger and thumb together to grab
5. **Release**: Separate fingers to drop the object

### Hand Gestures

| Gesture | Action | Description |
|---------|--------|-------------|
| 👆 Point | Move cursor | Index finger tip controls cursor position |
| 🤏 Pinch | Grab object | Bring index and thumb together (< 60px) |
| ✋ Release | Drop object | Separate fingers to release |

### Visual Feedback

- **Blue circle**: Hand cursor (normal)
- **Green circle**: Pinch detected (grabbing)
- **"PINCH" text**: Appears when pinching
- **Warning**: "Show your hand to the camera!" when no hand detected

## Game Features

### Categories (Rotating)

1. **Colors**: Red, Blue, Green
   - Objects: Apple, Strawberry, Sky, Ocean, Grass, Tree

2. **Animals vs Plants**: Animals, Plants
   - Objects: Cat, Dog, Bird, Flower, Tree, Cactus

3. **Shapes**: Round, Pointy
   - Objects: Circle, Ball, Triangle, Star, Square, Diamond

4. **Food Groups**: Fruits, Vegetables
   - Objects: Apple, Banana, Orange, Carrot, Broccoli, Tomato

### Gameplay

- **10 rounds** total
- **3 objects** per round
- **2-3 bins** per round
- **Visual feedback**: Green flash (correct), red shake (wrong)
- **Metrics tracking**: Accuracy, speed, errors

### Controls

**Mouse Version:**
- Click and drag objects
- Release over bins to drop
- ESC to exit

**Hand Tracking Version:**
- Point to move cursor
- Pinch to grab
- Release to drop
- ESC to exit

## Metrics Returned

Both versions return the same metrics dictionary:

```python
{
    "objects_sorted": 30,        # Total objects placed
    "correct": 28,               # Correct placements
    "wrong_bins": 2,             # Incorrect attempts
    "accuracy": 93.3,            # Percentage correct
    "avg_time": 4.5,             # Average seconds per round
    "rounds_completed": 10,      # Rounds finished
    "mode": "mouse" | "hand_tracking"  # Version used
}
```

## Integration with Launcher

### Using Mouse Version (Default)

In `main.py`, the current integration uses the mouse version:

```python
elif module_name == "grab_sort":
    from modules.grab_sort.grab_sort_game import run as run_module
    metrics = run_module(self.selected_child.child_id) or {}
```

### Switching to Hand Tracking Version

To use hand tracking instead, change the import in `main.py`:

```python
elif module_name == "grab_sort":
    from modules.grab_sort.grab_sort_game_handtracking import run as run_module
    metrics = run_module(self.selected_child.child_id) or {}
```

### Hybrid Approach (Recommended)

Let users choose at runtime:

```python
elif module_name == "grab_sort":
    # Try hand tracking first, fallback to mouse
    try:
        from modules.grab_sort.grab_sort_game_handtracking import run as run_module
        print("[Launcher] Using hand tracking mode")
    except ImportError:
        from modules.grab_sort.grab_sort_game import run as run_module
        print("[Launcher] Using mouse mode (hand tracking unavailable)")
    
    metrics = run_module(self.selected_child.child_id) or {}
```

## Testing

### Test Mouse Version
```bash
python -c "from modules.grab_sort.grab_sort_game import run; run('test')"
```

### Test Hand Tracking Version
```bash
python -c "from modules.grab_sort.grab_sort_game_handtracking import run; run('test')"
```

### Test Camera Setup
```python
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("Camera working!")
    cap.release()
else:
    print("Camera not available")
```

## Troubleshooting

### Hand Tracking Issues

**Camera not detected:**
- Check camera permissions
- Ensure no other app is using the camera
- Try different camera index: `cv2.VideoCapture(1)`

**Hand not detected:**
- Ensure good lighting
- Keep hand in frame
- Try adjusting detection confidence in code:
  ```python
  self.detector = HandDetector(detectionCon=0.7, maxHands=1)
  ```

**Pinch not working:**
- Adjust pinch threshold in Theme class:
  ```python
  PINCH_THRESHOLD = 70  # Increase for easier pinching
  ```

**Laggy performance:**
- Lower camera resolution
- Reduce FPS
- Close other applications

### Mouse Version Issues

**Objects not dragging:**
- Check mouse button is working
- Verify Pygame event handling
- Test with different mouse

**Performance issues:**
- Check system resources
- Reduce particle count
- Lower FPS if needed

## Architecture

### Class Structure

```
GrabSortGame
├── SortableObject (draggable items)
│   ├── update_position()
│   ├── check_collision()
│   └── draw()
├── CategoryBin (drop targets)
│   ├── accepts()
│   ├── animate_feedback()
│   └── draw()
└── Game Loop
    ├── _process_hand_tracking()  # Hand tracking only
    ├── setup_round()
    ├── start_drag()
    ├── update_drag()
    ├── end_drag()
    └── _update()
```

### Hand Tracking Pipeline

```
Camera Frame
    ↓
cv2.VideoCapture()
    ↓
Hand Detection (MediaPipe)
    ↓
Landmark Extraction
    ↓
Index Finger Position → Cursor
    ↓
Pinch Detection (finger distance)
    ↓
Drag/Drop Logic
    ↓
Pygame Rendering
```

## Performance

### Mouse Version
- **FPS**: 60
- **Memory**: ~50MB
- **CPU**: Low (<5%)

### Hand Tracking Version
- **FPS**: 30
- **Memory**: ~150MB
- **CPU**: Medium (15-25%)
- **Camera**: 1280x720 @ 30fps

## Future Enhancements

- [ ] Two-hand mode for multiplayer
- [ ] Gesture-based special actions
- [ ] Voice feedback
- [ ] Adaptive difficulty
- [ ] More categories
- [ ] Custom object images
- [ ] Sound effects
- [ ] Haptic feedback (if supported)

## Credits

- **Hand Tracking**: cvzone library by Murtaza Hassan
- **Pose Detection**: Google MediaPipe
- **Game Engine**: Pygame
- **Design**: Smart Learning System

## License

Part of the Smart Learning System for Early Education.
