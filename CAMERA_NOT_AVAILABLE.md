# Camera Not Available - Using Mouse Mode

## Issue
The camera is not accessible on your system. `cv2.VideoCapture(0)` is blocking/hanging during initialization.

## Common Causes
1. **No physical camera** - Laptop/desktop doesn't have a webcam
2. **Camera in use** - Another application is using the camera
3. **Permissions** - Windows hasn't granted camera access
4. **Driver issues** - Camera drivers not properly installed
5. **Virtual machine** - Running in VM without camera passthrough

## Solution: Use Mouse Mode

The good news is that the game works perfectly with mouse controls! The fallback system will automatically use the mouse version.

### How to Play with Mouse

1. Launch the game:
   ```bash
   python main.py
   ```

2. Select a child profile

3. Click "Grab & Sort"

4. You'll see:
   ```
   [Launcher] 🖱️ Grab & Sort: Using mouse mode
   ```

5. Use mouse controls:
   - **Move mouse** to position cursor
   - **Click and hold** to grab object
   - **Drag** to move object
   - **Release** to drop

### Mouse Version Features
- ✓ Full game functionality
- ✓ All sorting challenges
- ✓ Visual feedback
- ✓ Score tracking
- ✓ No camera required
- ✓ Works on any system

## To Enable Camera (If You Have One)

### Check Camera Access

1. **Windows Settings**:
   - Open Settings → Privacy → Camera
   - Enable "Allow apps to access your camera"
   - Enable for desktop apps

2. **Close other camera apps**:
   - Close Zoom, Teams, Skype, etc.
   - Check Task Manager for camera processes

3. **Test camera**:
   - Open Windows Camera app
   - If it works there, the camera is functional

### If Camera Works in Other Apps

The issue might be with OpenCV's camera access. Try:

1. **Different camera index**:
   Edit `modules/grab_sort/grab_sort_advanced.py`:
   ```python
   self.camera = cv2.VideoCapture(1)  # Try 1, 2, 3, etc.
   ```

2. **DirectShow backend** (Windows-specific):
   ```python
   self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
   ```

## Recommended: Use Mouse Mode

Since the camera isn't working, I recommend using the mouse version which:
- Works immediately without any setup
- Provides the same gameplay experience
- Tracks the same metrics
- Requires no troubleshooting

The mouse version is production-ready and fully functional!

## Current Status

✅ **Mouse Mode**: Ready to use  
⚠️ **Camera Mode**: Not accessible  
✅ **Game**: Fully functional with mouse  

**Play now**: `python main.py` → Select profile → Click "Grab & Sort"

The game will automatically use mouse mode and work perfectly!
