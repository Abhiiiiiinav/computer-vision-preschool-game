# Hand Tracking Integration Guide

## Overview

I've created a hand-tracking version of the Grab & Sort game that uses OpenCV and cvzone to detect hand gestures. Children can now drag objects using hand movements instead of a mouse!

## What Was Created

### New File
- `modules/grab_sort/grab_sort_game_handtracking.py` - Hand tracking version

### Documentation
- `modules/grab_sort/README.md` - Complete module documentation

## Key Features

### Hand Gestures
- 👆 **Point**: Index finger controls cursor
- 🤏 **Pinch**: Bring fingers together to grab (< 60px distance)
- ✋ **Release**: Separate fingers to drop

### Visual Feedback
- Blue circle = normal cursor
- Green circle = pinching/grabbing
- "PINCH" text appears when grabbing
- Warning message if no hand detected

## Installation

### Step 1: Install Dependencies

```bash
pip install opencv-python
pip install cvzone
pip install mediapipe
```

### Step 2: Test Camera

```bash
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK!' if cap.isOpened() else 'Camera Error'); cap.release()"
```

### Step 3: Test Hand Tracking Module

```bash
python modules/grab_sort/grab_sort_game_handtracking.py
```

## Integration Options

### Option 1: Replace Mouse Version (Simple)

Edit `main.py` line ~935:

**Before:**
```python
elif module_name == "grab_sort":
    from modules.grab_sort.grab_sort_game import run as run_module
    metrics = run_module(self.selected_child.child_id) or {}
```

**After:**
```python
elif module_name == "grab_sort":
    from modules.grab_sort.grab_sort_game_handtracking import run as run_module
    metrics = run_module(self.selected_child.child_id) or {}
```

### Option 2: Automatic Fallback (Recommended)

This tries hand tracking first, falls back to mouse if unavailable:

```python
elif module_name == "grab_sort":
    try:
        # Try hand tracking version
        from modules.grab_sort.grab_sort_game_handtracking import run as run_module
        print("[Launcher] Using Grab & Sort with hand tracking")
    except ImportError as e:
        # Fallback to mouse version
        from modules.grab_sort.grab_sort_game import run as run_module
        print(f"[Launcher] Hand tracking unavailable ({e}), using mouse mode")
    
    metrics = run_module(self.selected_child.child_id) or {}
```

### Option 3: User Choice (Advanced)

Add a settings menu to let users choose:

```python
# In your settings/config
GRAB_SORT_MODE = "hand_tracking"  # or "mouse"

# In main.py
elif module_name == "grab_sort":
    if GRAB_SORT_MODE == "hand_tracking":
        from modules.grab_sort.grab_sort_game_handtracking import run as run_module
    else:
        from modules.grab_sort.grab_sort_game import run as run_module
    
    metrics = run_module(self.selected_child.child_id) or {}
```

## How It Works

### Technical Flow

```
1. Camera Initialization
   └─> cv2.VideoCapture(0) at 1280x720

2. Hand Detection Loop (30 FPS)
   ├─> Capture frame
   ├─> Flip horizontally (mirror effect)
   ├─> Detect hand with MediaPipe
   └─> Extract 21 hand landmarks

3. Gesture Recognition
   ├─> Index finger tip (landmark 8) → cursor position
   ├─> Distance between index & thumb → pinch detection
   └─> Scale coordinates: camera (1280x720) → game (1024x768)

4. Game Logic
   ├─> Cursor hovers over object → highlight
   ├─> Pinch detected → start dragging
   ├─> Move hand → object follows
   ├─> Release pinch → drop object
   └─> Check bin collision → feedback

5. Visual Rendering
   ├─> Draw game elements (objects, bins)
   ├─> Draw hand cursor indicator
   └─> Show pinch status
```

### Code Comparison

| Feature | Mouse Version | Hand Tracking Version |
|---------|--------------|----------------------|
| Input | pygame.mouse | cv2 + cvzone |
| FPS | 60 | 30 |
| Dependencies | pygame only | pygame + opencv + cvzone |
| Cursor | Mouse pointer | Index finger tip |
| Grab | Click | Pinch gesture |
| Release | Release button | Separate fingers |
| Memory | ~50MB | ~150MB |
| CPU | Low | Medium |

## Testing Checklist

- [ ] Install dependencies (opencv, cvzone, mediapipe)
- [ ] Test camera access
- [ ] Run hand tracking module standalone
- [ ] Verify hand detection works
- [ ] Test pinch gesture sensitivity
- [ ] Check cursor scaling (camera → game coords)
- [ ] Test object dragging
- [ ] Verify bin collision detection
- [ ] Test all 10 rounds
- [ ] Check metrics are returned correctly
- [ ] Test ESC key exit
- [ ] Verify session logging

## Troubleshooting

### Camera Issues

**Problem**: Camera not opening
```python
# Solution: Try different camera index
self.camera = cv2.VideoCapture(1)  # or 2, 3, etc.
```

**Problem**: Permission denied
- Grant camera permissions to Python/Terminal
- Check system privacy settings
- Close other apps using camera

### Hand Detection Issues

**Problem**: Hand not detected
```python
# Solution: Lower detection confidence
self.detector = HandDetector(detectionCon=0.6, maxHands=1)
```

**Problem**: Too sensitive
```python
# Solution: Increase confidence
self.detector = HandDetector(detectionCon=0.9, maxHands=1)
```

### Pinch Gesture Issues

**Problem**: Pinch not registering
```python
# Solution: Increase threshold in Theme class
PINCH_THRESHOLD = 80  # Default is 60
```

**Problem**: Too sensitive (grabs without pinching)
```python
# Solution: Decrease threshold
PINCH_THRESHOLD = 40
```

### Performance Issues

**Problem**: Laggy gameplay
```python
# Solution 1: Lower camera resolution
self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Solution 2: Reduce FPS
FPS = 20  # Default is 30
```

## Comparison: Mouse vs Hand Tracking

### Advantages of Hand Tracking

✅ More engaging for young children
✅ No mouse required (touchless)
✅ Develops hand-eye coordination
✅ Natural gesture-based interaction
✅ Fun "magic" feeling
✅ Works well for group activities

### Advantages of Mouse

✅ More precise control
✅ Lower system requirements
✅ No camera needed
✅ Works in any lighting
✅ Faster performance (60 FPS)
✅ No privacy concerns

### Recommendation

Use **automatic fallback** (Option 2) to get the best of both worlds:
- Hand tracking when available (more engaging)
- Mouse as backup (always works)

## Example Integration Code

Here's the complete code to add to `main.py`:

```python
def _launch_module(self, module_name: str):
    """Launch a module and log the session when it returns."""
    if not self.selected_child:
        return

    print(f"\n[Launcher] Starting module: {module_name}")
    print(f"[Launcher] Child: {self.selected_child.name} (ID: {self.selected_child.child_id})")

    start_time = time.time()
    metrics = {}

    try:
        # Import and run the module
        if module_name == "ball_tracking":
            self._launch_ball_tracking()
            metrics = {"game": "ball_tracking", "mode": "pygame"}
        
        elif module_name == "grab_sort":
            # Try hand tracking first, fallback to mouse
            try:
                from modules.grab_sort.grab_sort_game_handtracking import run as run_module
                print("[Launcher] 🤚 Using hand tracking mode")
            except ImportError as e:
                from modules.grab_sort.grab_sort_game import run as run_module
                print(f"[Launcher] 🖱️ Using mouse mode (hand tracking unavailable: {e})")
            
            metrics = run_module(self.selected_child.child_id) or {}
        
        # ... rest of modules ...
        
    except ImportError:
        print(f"[Launcher] Module '{module_name}' is not yet implemented.")
        self._show_coming_soon(module_name)
        return
    except Exception as e:
        print(f"[Launcher] Module '{module_name}' error: {e}")
        metrics = {"error": str(e)}

    # ... rest of session logging ...
```

## Next Steps

1. **Install dependencies**:
   ```bash
   pip install opencv-python cvzone mediapipe
   ```

2. **Test standalone**:
   ```bash
   python modules/grab_sort/grab_sort_game_handtracking.py
   ```

3. **Integrate with launcher** (choose Option 2 - Automatic Fallback)

4. **Test from main menu**:
   ```bash
   python main.py
   ```

5. **Adjust settings** if needed (pinch threshold, detection confidence)

## Future Enhancements

- [ ] Add two-hand mode for multiplayer
- [ ] Implement gesture-based special actions (wave to shuffle, etc.)
- [ ] Add voice commands
- [ ] Create gesture tutorial screen
- [ ] Add hand tracking to other modules (Who's That?, Pose Matching)
- [ ] Implement gesture recording for custom actions

## Resources

- **cvzone Documentation**: https://github.com/cvzone/cvzone
- **MediaPipe Hands**: https://google.github.io/mediapipe/solutions/hands.html
- **OpenCV Python**: https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html

## Support

If you encounter issues:
1. Check camera permissions
2. Verify dependencies are installed
3. Test camera separately
4. Check console for error messages
5. Try adjusting detection parameters

---

**Ready to add hand tracking to your Smart Learning System!** 🚀
