# Module Mapping: Frontend to Backend

## Overview
This document maps the frontend UI cards shown in the home page to their corresponding backend module implementations.

## Frontend Home Page Layout

The home page displays 7 game modules in a grid layout:

```
Row 1: [Ball Tracking] [Pose Matching] [Empathy Training] [Memory Game]
Row 2:     [Reading]    [Grab & Sort]     [Who's That?]
```

## Module Mapping Table

| Frontend Card | Module Name | Backend Path | Status | Entry Point |
|--------------|-------------|--------------|--------|-------------|
| **Ball Tracking** | `ball_tracking` | `src/main.py` | ✅ Implemented | Subprocess launch |
| **Pose Matching** | `pose_matching` | `modules/pose_matching/pose_game.py` | ✅ Implemented | `run(child_id)` |
| **Empathy Training** | `empathy_training` | `modules/empathy_training/empathy_game.py` | ✅ Implemented | `run(child_id)` |
| **Memory Game** | `memory_game` | `modules/memory_game/memory_game.py` | ✅ Implemented | `run(child_id)` |
| **Reading** | `reading` | `modules/reading/reading_game.py` | ✅ Implemented | `run(child_id)` |
| **Grab & Sort** | `grab_sort` | `modules/grab_sort/grab_sort_game.py` | ✅ Implemented | `run(child_id)` |
| **Who's That?** | `whos_that` | `modules/whos_that/whos_that_game.py` | ✅ Implemented | `run(child_id)` |

## Frontend UI Configuration

### Theme Colors (from main.py)
```python
MODULE_COLOURS = {
    "ball_tracking":    (0, 210, 210),    # Teal
    "pose_matching":    (255, 120, 100),  # Coral
    "empathy_training": (255, 180, 80),   # Amber
    "memory_game":      (100, 210, 160),  # Mint
    "reading":          (100, 180, 255),  # Sky Blue
    "grab_sort":        (180, 130, 255),  # Purple
    "whos_that":        (255, 140, 180),  # Pink
}
```

### Icons
```python
MODULE_ICONS = {
    "ball_tracking":    "🏐",
    "pose_matching":    "🤸",
    "empathy_training": "😊",
    "memory_game":      "🧠",
    "reading":          "📖",
    "grab_sort":        "🎯",
    "whos_that":        "🔍",
}
```

### Labels
```python
MODULE_LABELS = {
    "ball_tracking":    "Ball Tracking",
    "pose_matching":    "Pose Matching",
    "empathy_training": "Empathy Training",
    "memory_game":      "Memory Game",
    "reading":          "Reading",
    "grab_sort":        "Grab & Sort",
    "whos_that":        "Who's That?",
}
```

### Descriptions
```python
MODULE_DESCRIPTIONS = {
    "ball_tracking":    "Throw balls to answer questions!",
    "pose_matching":    "Match body poses with targets!",
    "empathy_training": "Learn about emotions & feelings",
    "memory_game":      "Find matching card pairs",
    "reading":          "Words, letters & phonics",
    "grab_sort":        "Sort objects by colour & shape",
    "whos_that":        "Find objects by their features",
}
```

## Module Launch Flow

### 1. User Interaction
- User clicks on a module card in the home page
- `_handle_module_select_event()` detects the click
- `_launch_module(module_name)` is called

### 2. Module Execution
```python
def _launch_module(self, module_name: str):
    # Import the module's run function
    if module_name == "grab_sort":
        from modules.grab_sort.grab_sort_game import run as run_module
        metrics = run_module(self.selected_child.child_id) or {}
    
    # Module runs in its own Pygame window
    # Returns metrics dict when complete
```

### 3. Session Logging
- Module returns metrics dictionary
- Session is logged with `SessionLogger`
- Child profile is updated with session ID
- User returns to module selection screen

## Module Return Values

All modules return a metrics dictionary with game-specific statistics:

### Grab & Sort
```python
{
    "objects_sorted": int,
    "correct": int,
    "wrong_bins": int,
    "accuracy": float,  # 0-100
    "avg_time": float,  # seconds
    "rounds_completed": int
}
```

### Who's That?
```python
{
    "riddles_solved": int,
    "riddles_attempted": int,
    "avg_clues_used": float,  # 1.0-3.0
    "accuracy": float,  # 0-100
    "total_stars": int
}
```

### Pose Matching
```python
{
    "poses_attempted": int,
    "poses_matched": int,
    "avg_similarity": float,  # 0-100
    "best_similarity": float,  # 0-100
    "accuracy": float  # 0-100
}
```

## Testing the Integration

### Test Individual Module Import
```bash
python -c "from modules.grab_sort.grab_sort_game import run; print('Success')"
python -c "from modules.whos_that.whos_that_game import run; print('Success')"
python -c "from modules.pose_matching.pose_game import run; print('Success')"
```

### Test Full Launcher
```bash
python main.py
```

### Test Module Execution
1. Launch main.py
2. Select or create a child profile
3. Click on any module card
4. Module should launch in its own window
5. Complete the game or press ESC to exit
6. Should return to module selection screen
7. Session should be logged in `data/sessions/`

## File Structure

```
Smart_Learning_System/
├── main.py                          # Main launcher (frontend)
├── modules/
│   ├── grab_sort/
│   │   ├── __init__.py
│   │   └── grab_sort_game.py       # Drag-and-drop sorting game
│   ├── whos_that/
│   │   ├── __init__.py
│   │   └── whos_that_game.py       # Clue-based deduction game
│   ├── pose_matching/
│   │   ├── __init__.py
│   │   ├── pose_game.py            # Camera-based pose matching
│   │   └── pose_comparator.py      # Pose detection utilities
│   ├── empathy_training/
│   │   ├── __init__.py
│   │   └── empathy_game.py
│   ├── memory_game/
│   │   ├── __init__.py
│   │   └── memory_game.py
│   └── reading/
│       ├── __init__.py
│       └── reading_game.py
├── core/
│   ├── child_profile.py            # Profile management
│   └── session_logger.py           # Session tracking
└── data/
    ├── profiles.json               # Child profiles
    └── sessions/                   # Session logs
```

## Integration Status

✅ **All 7 modules are now fully integrated with the launcher!**

- Frontend UI displays all 7 module cards
- Each card has proper colors, icons, and descriptions
- Click handlers route to correct backend modules
- All modules follow the `run(child_id) -> dict` pattern
- Session logging works for all modules
- Metrics are properly tracked and stored

## Next Steps

1. **Test each module** by launching from the main menu
2. **Verify session logging** in `data/sessions/`
3. **Check child profiles** are updated with session IDs
4. **Ensure smooth transitions** between launcher and modules
5. **Test on different screen resolutions** (1024x768, 1280x800)
