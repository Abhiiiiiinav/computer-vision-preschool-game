# Hand Tracking Grab & Sort - Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install opencv-python cvzone mediapipe
```

### 2. Test Your Camera

```bash
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera works!' if cap.isOpened() else 'Camera failed'); cap.release()"
```

If camera fails, try index 1 or 2:
```bash
python -c "import cv2; cap = cv2.VideoCapture(1); print('Camera 1 works!' if cap.isOpened() else 'Try another index'); cap.release()"
```

### 3. Run the Hand Tracking Game

```bash
python modules/grab_sort/grab_sort_handtracking_enhanced.py
```

Or from Python:
```python
from modules.grab_sort.grab_sort_handtracking_enhanced import run

result = run(child_id="student_001", camera_index=0)
print(result)
```

---

## How to Play

1. **Show your hand** to the camera
2. **Pinch fingers together** (index + middle finger) to grab objects
3. **Move your hand** to drag the object
4. **Release fingers** to drop into bins
5. **Match objects** to the correct category bins

---

## Camera Index Troubleshooting

If the camera doesn't work with index 0, try:

```python
# Try different camera indices
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f"Camera {i} works!")
        cap.release()
```

Common indices:
- **0**: Built-in laptop camera
- **1**: External USB webcam
- **2**: Second external camera

---

## Hand Tracking Controls

### Grab Gesture
- Bring **index finger** and **middle finger** close together (< 30 pixels apart)
- Object will turn **green** when grabbed

### Release Gesture
- Separate fingers
- Object drops into bin below

### Visual Feedback
- **Cyan circle**: Hand detected, not grabbing
- **Green circle**: Grabbing active
- **Green border**: Object is being dragged

---

## Features

✅ **Hand tracking** with CVZone + MediaPipe  
✅ **API integration** - loads questions from backend  
✅ **Offline fallback** - works without backend  
✅ **AI recommendations** - shows after game  
✅ **Session tracking** - saves progress  
✅ **Multiple categories** - colors, animals, shapes, food  

---

## Troubleshooting

### "Hand tracking not available"
```bash
pip install cvzone mediapipe opencv-python
```

### Camera window doesn't open
- Check camera permissions
- Try different camera_index (0, 1, or 2)
- Ensure no other app is using the camera

### Hand not detected
- Ensure good lighting
- Keep hand 1-2 feet from camera
- Show full hand with fingers spread
- Adjust `detectionCon` in code (default 0.8)

### Grabbing too sensitive/not sensitive
Edit `grab_threshold` in code:
```python
self.grab_threshold = 30  # Lower = more sensitive, Higher = less sensitive
```

### Game crashes on start
- Verify all dependencies installed
- Check camera is connected
- Try mouse mode instead (use grab_sort_game.py)

---

## Configuration Options

### Camera Settings
```python
game = GrabSortHandTracking(
    child_id="student_001",
    camera_index=0  # Change to 1 or 2 if needed
)
```

### Detection Sensitivity
In `_init_pygame()`:
```python
self.detector = HandDetector(
    detectionCon=0.8,  # 0.5 = more sensitive, 0.9 = less sensitive
    maxHands=1
)
```

### Grab Threshold
In `__init__()`:
```python
self.grab_threshold = 30  # Distance in pixels
```

---

## Integration with Existing System

The hand tracking version integrates seamlessly:

1. **Uses same API** - GameAPIIntegration mixin
2. **Same question format** - loads from assets/questions/
3. **Same backend** - saves sessions to API
4. **Same recommendations** - displays AI suggestions

Switch between modes:
```python
# Mouse mode
from modules.grab_sort.grab_sort_game import run as run_mouse
run_mouse(child_id="student_001")

# Hand tracking mode
from modules.grab_sort.grab_sort_handtracking_enhanced import run as run_hand
run_hand(child_id="student_001", camera_index=0)
```

---

## Performance Tips

1. **Close other camera apps** before starting
2. **Good lighting** improves detection
3. **Solid background** helps hand detection
4. **Keep hand in frame** at all times
5. **Smooth movements** work better than jerky ones

---

## Adding Custom Content

Teachers can add words/questions using the same methods:

### Method 1: Edit JSON files
```bash
# Edit these files:
assets/questions/colors.json
assets/questions/animals.json
assets/questions/shapes.json
assets/questions/food_groups.json
```

### Method 2: Use Backend API
```bash
# Start backend
python backend/main.py

# Add questions via API
curl -X POST http://localhost:8000/api/questions \
  -H "Content-Type: application/json" \
  -d '{"question": "Elephant", "category": "animals", ...}'
```

See `TEACHER_CONTENT_GUIDE.md` for full details.

---

## Example Session

```
Starting Grab & Sort with Hand Tracking...
Make sure your camera is connected!
Pinch your index and middle fingers together to grab objects

[GrabSort] ✓ Hand tracking enabled
[GrabSort] ✓ RecommendationsUI initialized
[GrabSort] Loading questions from API...
[GrabSort] Loaded 6 questions for category: colors

Round 1/10 - Correct: 3, Wrong: 0
Round 2/10 - Correct: 6, Wrong: 1
...
Round 10/10 - Correct: 28, Wrong: 2

✓ Session saved to cloud
[GrabSort] Displaying AI recommendations

Game Over! Results: {
  'objects_sorted': 30,
  'correct': 28,
  'wrong_bins': 2,
  'accuracy': 93.3,
  'avg_time': 8.5,
  'rounds_completed': 10
}
```

---

## Next Steps

1. ✅ Test with your camera
2. ✅ Add custom questions (see TEACHER_CONTENT_GUIDE.md)
3. ✅ Adjust sensitivity if needed
4. ✅ Try different categories
5. ✅ Review AI recommendations after playing

Enjoy the hand tracking experience! 🎮✋
