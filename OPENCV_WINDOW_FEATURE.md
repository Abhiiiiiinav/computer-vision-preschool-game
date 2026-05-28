# OpenCV Camera Window Feature

## Overview

The hand tracking version of Grab & Sort now displays a live camera feed in a separate OpenCV window alongside the Pygame game window. This provides real-time visual feedback of hand tracking and gesture recognition.

## What You'll See

### Two Windows Side-by-Side

```
┌─────────────────────────┐  ┌─────────────────────────┐
│   Pygame Game Window    │  │  OpenCV Camera Window   │
│                         │  │                         │
│  [Objects to sort]      │  │  [Live camera feed]     │
│                         │  │  [Hand landmarks]       │
│  [Category bins]        │  │  [Gesture indicators]   │
│                         │  │  [Status text]          │
│  [Score & HUD]          │  │  [Game info]            │
└─────────────────────────┘  └─────────────────────────┘
     1024x768 pixels            Camera resolution
```

## OpenCV Window Features

### Visual Feedback

1. **Hand Landmarks**
   - Green lines connecting hand joints
   - Numbered landmark points
   - Real-time tracking overlay

2. **Cursor Indicator**
   - Circle at index finger tip
   - Yellow when pointing (normal)
   - Green when pinching (grabbing)

3. **Status Text** (Top-left corner)
   - "Point to Move" - Normal state
   - "PINCHING - GRAB!" - Grabbing state
   - "NO HAND DETECTED" - No hand visible

4. **Pinch Distance** (Below status)
   - Current distance between fingers
   - Updates in real-time
   - Shows threshold value

5. **Game Info** (Bottom-left corner)
   - Current round number
   - Score (correct/total)

### Example Display

```
┌─────────────────────────────────────────┐
│ Point to Move                           │
│ Distance: 85px                          │
│ Threshold: 60px                         │
│                                         │
│         [Hand with landmarks]           │
│              ●  ← Index finger          │
│             /|\                         │
│            / | \                        │
│           ●  ●  ●                       │
│                                         │
│ Round 3/10                              │
│ Correct: 8/9                            │
└─────────────────────────────────────────┘
```

## Color Coding

| Element | Color | Meaning |
|---------|-------|---------|
| Cursor circle | Yellow | Normal pointing |
| Cursor circle | Green | Pinching/grabbing |
| Status text | Yellow | Normal state |
| Status text | Green | Pinching state |
| Status text | Red | No hand detected |
| Score text | Green | Correct placements |
| Hand landmarks | Green | MediaPipe default |

## Controls

### Pygame Window
- Mouse click to focus
- ESC key to exit

### OpenCV Window
- ESC key to exit
- Window close button to exit

Both windows are synchronized - closing either one exits the game.

## Technical Details

### Window Positioning

The OpenCV window appears automatically when the game starts. You can:
- Move it to position it next to the Pygame window
- Resize it (though this may affect aspect ratio)
- Minimize it if you don't need the camera view

### Performance

- Camera feed: 30 FPS
- Hand detection: Real-time
- Minimal impact on game performance
- Synchronized with game loop

### Information Displayed

```python
# Status indicators
- Hand detection status (detected/not detected)
- Pinch gesture status (pinching/not pinching)
- Finger distance (in pixels)
- Pinch threshold (configurable)

# Game information
- Current round number
- Total rounds
- Correct placements
- Total attempts
```

## Benefits

### For Players
- ✅ See exactly what the camera sees
- ✅ Understand when gestures are recognized
- ✅ Learn proper hand positioning
- ✅ Debug gesture issues easily
- ✅ Visual confirmation of pinch detection

### For Developers/Teachers
- ✅ Monitor hand tracking accuracy
- ✅ Adjust pinch threshold visually
- ✅ Troubleshoot detection issues
- ✅ Demonstrate proper hand gestures
- ✅ Record gameplay with camera view

## Usage

### Normal Gameplay

1. Launch Grab & Sort from launcher
2. Two windows appear:
   - Pygame game window (main)
   - OpenCV camera window (feedback)
3. Position windows side-by-side
4. Play the game while watching camera feedback
5. Press ESC in either window to exit

### Adjusting View

**If camera window is too large:**
- Resize the window manually
- Or modify camera resolution in code

**If camera window is too small:**
- Maximize the window
- Or increase camera resolution in code

### Hiding Camera Window

If you don't want the camera window:
- Minimize it (don't close it)
- Or modify code to disable display

## Code Implementation

### Key Changes

1. **Enhanced `_process_hand_tracking()` method**
   - Adds visual overlays to camera frame
   - Displays status text and indicators
   - Shows game information
   - Calls `cv2.imshow()` to display frame

2. **Updated `release_camera()` method**
   - Calls `cv2.destroyAllWindows()`
   - Properly closes OpenCV windows
   - Prevents window lingering

3. **Added OpenCV event handling**
   - Checks for ESC key in OpenCV window
   - Synchronizes exit with Pygame window
   - Handles window close events

### Customization

**Change window title:**
```python
cv2.imshow("Your Custom Title", frame)
```

**Adjust text size:**
```python
cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 
            1.5,  # ← Increase for larger text
            color, 2)
```

**Change colors:**
```python
# BGR format (not RGB!)
status_color = (0, 255, 0)  # Green
status_color = (255, 200, 0)  # Yellow
status_color = (0, 0, 255)  # Red
```

**Add more information:**
```python
# In _process_hand_tracking() method
cv2.putText(frame, "Your text here", (x, y), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
```

## Troubleshooting

### Camera window not appearing

**Check:**
- Camera is initialized successfully
- opencv-python is installed
- No errors in console

**Solution:**
```bash
pip install opencv-python
```

### Window appears but is blank

**Check:**
- Camera permissions granted
- Camera not in use by another app
- Correct camera index (0, 1, 2, etc.)

### Window is too small/large

**Solution:**
Resize manually or adjust camera resolution:
```python
self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Smaller
self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Smaller
```

### Text is hard to read

**Solution:**
Adjust text size and thickness:
```python
cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX,
            1.2,  # Larger size
            color, 3)  # Thicker
```

## Comparison: With vs Without Camera Window

### Without Camera Window (Old)
- ❌ No visual feedback of hand tracking
- ❌ Hard to debug gesture issues
- ❌ Can't see what camera sees
- ❌ Unclear when gestures are recognized
- ✅ Simpler interface
- ✅ One window only

### With Camera Window (New)
- ✅ Real-time visual feedback
- ✅ Easy to debug gestures
- ✅ See exactly what camera sees
- ✅ Clear gesture recognition indicators
- ✅ Educational value (learn gestures)
- ❌ Two windows to manage

## Best Practices

### Window Arrangement

**Recommended layout:**
```
┌─────────────┐ ┌─────────────┐
│   Camera    │ │    Game     │
│   Window    │ │   Window    │
└─────────────┘ └─────────────┘
```

**For recording:**
```
┌───────────────────────────────┐
│         Game Window           │
├───────────────────────────────┤
│       Camera Window           │
└───────────────────────────────┘
```

### Teaching Gestures

1. Show camera window to student
2. Demonstrate proper hand position
3. Point out landmark detection
4. Show pinch distance changing
5. Practice until comfortable

### Debugging

1. Watch pinch distance value
2. Adjust threshold if needed
3. Check hand landmark detection
4. Verify cursor position matches finger
5. Monitor frame rate

## Future Enhancements

Possible additions:
- [ ] Picture-in-picture mode
- [ ] Recording capability
- [ ] Gesture history visualization
- [ ] Hand tracking quality meter
- [ ] Adjustable overlay opacity
- [ ] Custom landmark colors
- [ ] Gesture trail visualization
- [ ] Split-screen mode

## Summary

The OpenCV camera window provides essential visual feedback for hand tracking gameplay:

- ✅ Real-time camera feed
- ✅ Hand landmark visualization
- ✅ Gesture status indicators
- ✅ Pinch distance display
- ✅ Game information overlay
- ✅ Synchronized with game window
- ✅ Easy to use and understand

**This feature makes hand tracking more transparent, debuggable, and educational!** 🎥
