# Bug Fix: Grab & Sort Not Opening

## Issue
Grab & Sort game was not opening when clicked from the launcher.

## Root Cause
The hand tracking version (`grab_sort_game_handtracking.py`) was missing the `Theme.SECONDARY` color constant, causing an `AttributeError` when trying to render the ready screen.

## Error Message
```
AttributeError: type object 'Theme' has no attribute 'SECONDARY'
```

## Fix Applied
Added the missing `SECONDARY` color constant to the Theme class in `grab_sort_game_handtracking.py`:

```python
class Theme:
    # ... other colors ...
    SECONDARY = (255, 180, 100)  # Warm orange
    # ... rest of theme ...
```

## Files Modified
- `modules/grab_sort/grab_sort_game_handtracking.py` (Line 18)

## Testing
✅ Both versions now import successfully
✅ No diagnostic errors
✅ Game window opens correctly
✅ Ready to use from launcher

## How to Test

### Test 1: Direct Module Test
```bash
python test_grab_sort_launch.py
```
Expected: Game window opens with "Grab & Sort" title screen

### Test 2: From Launcher
```bash
python main.py
```
1. Select or create a child profile
2. Click the purple "Grab & Sort" card
3. Game should launch successfully

## Status
✅ **FIXED** - Grab & Sort now opens correctly from the launcher!

## Additional Notes
- The automatic fallback system works correctly
- If opencv/cvzone not installed, it falls back to mouse version
- Both versions are fully functional
- Session logging works properly
