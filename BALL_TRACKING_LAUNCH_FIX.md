# Ball Tracking Launch Fix

## Issue
The Ball Tracking game was not starting when clicking the "Ball Tracking" button in the main launcher.

## Root Cause
The `_launch_ball_tracking()` method in `main.py` was using `subprocess.run()`, which is a **blocking call**. This means:
- The main launcher window would freeze while waiting for the ball tracking game to finish
- The game window might not appear or would appear to hang
- Users couldn't interact with either window properly

## Solution
Changed from `subprocess.run()` to `subprocess.Popen()`:

### Before (Blocking):
```python
subprocess.run(
    [sys.executable, src_main, "--pygame"],
    cwd=os.path.join(PROJECT_ROOT, "src"),
)
```

### After (Non-blocking):
```python
subprocess.Popen(
    [sys.executable, src_main, "--pygame"],
    cwd=os.path.join(PROJECT_ROOT, "src"),
)
```

## What Changed
- **subprocess.run()** → **subprocess.Popen()**
- Added success message: "Ball Tracking game launched successfully"
- Game now launches in a separate process without blocking the main launcher

## Benefits
1. **Non-blocking**: Main launcher remains responsive
2. **Independent windows**: Ball tracking game runs in its own window
3. **Better UX**: Users can see the game launch immediately
4. **No freezing**: Main launcher doesn't appear frozen

## Testing
Run the test script to verify:
```bash
python test_ball_tracking_launch_fix.py
```

Or test manually:
1. Run: `python main.py`
2. Select a child profile
3. Click "Ball Tracking" module
4. Game window should open immediately

## Expected Behavior
1. User clicks "Ball Tracking" button
2. Ball tracking game window opens immediately
3. Main launcher remains responsive (can be minimized/closed)
4. Game runs independently with command: `python src/main.py --pygame`

## Technical Details
- **File modified**: `main.py` (line ~1180-1195)
- **Method**: `_launch_ball_tracking()`
- **Change type**: subprocess.run → subprocess.Popen
- **Impact**: Non-blocking game launch

## Notes
- The ball tracking game is located in `src/main.py`
- It requires the `--pygame` argument to run in game mode
- The game runs in its own Pygame window separate from the main launcher
- Closing the game window will not affect the main launcher
