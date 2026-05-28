# Hand Tracking Quick Start

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies (One Time)

```bash
pip install opencv-python cvzone mediapipe
```

### 2. Test It Works

```bash
python modules/grab_sort/grab_sort_game_handtracking.py
```

### 3. Integrate with Launcher

Edit `main.py` around line 935, replace the grab_sort section:

```python
elif module_name == "grab_sort":
    try:
        from modules.grab_sort.grab_sort_game_handtracking import run as run_module
        print("[Launcher] 🤚 Hand tracking mode")
    except ImportError:
        from modules.grab_sort.grab_sort_game import run as run_module
        print("[Launcher] 🖱️ Mouse mode")
    metrics = run_module(self.selected_child.child_id) or {}
```

## 🎮 How to Play

1. **Launch the game** from main menu
2. **Show your hand** to the camera
3. **Point** with index finger to move cursor
4. **Pinch** fingers together to grab objects
5. **Release** pinch to drop into bins

## 🎯 Hand Gestures

| Gesture | Action |
|---------|--------|
| 👆 Point | Move cursor |
| 🤏 Pinch | Grab object |
| ✋ Release | Drop object |

## ⚙️ Adjust Settings

### Make Pinch Easier

In `grab_sort_game_handtracking.py`, line 47:

```python
PINCH_THRESHOLD = 80  # Increase from 60
```

### Make Hand Detection Easier

In `grab_sort_game_handtracking.py`, line 283:

```python
self.detector = HandDetector(detectionCon=0.6, maxHands=1)  # Lower from 0.8
```

## 🐛 Troubleshooting

**Camera not working?**
- Grant camera permissions
- Close other apps using camera
- Try: `cv2.VideoCapture(1)` instead of `(0)`

**Hand not detected?**
- Improve lighting
- Keep hand in frame
- Lower detection confidence (see above)

**Pinch not working?**
- Adjust PINCH_THRESHOLD (see above)
- Make sure fingers are clearly visible

## 📊 What You Get

Both versions return the same metrics:

```python
{
    "objects_sorted": 30,
    "correct": 28,
    "wrong_bins": 2,
    "accuracy": 93.3,
    "avg_time": 4.5,
    "rounds_completed": 10,
    "mode": "hand_tracking"  # or "mouse"
}
```

## 📚 Full Documentation

- **Complete Guide**: `HAND_TRACKING_INTEGRATION.md`
- **Visual Demo**: `HAND_TRACKING_DEMO.txt`
- **Module README**: `modules/grab_sort/README.md`

## ✅ That's It!

You now have hand tracking integrated into your Grab & Sort game. Kids can play using natural hand gestures instead of a mouse!

**Questions?** Check the full documentation files listed above.
