# Analytics Folder Information

## Current Structure

```
analytics/
├── __init__.py
├── velocity_calculator.py    # Calculates learning velocity per student
├── velocity_dashboard.py     # Generates velocity charts
├── milestone_map.py          # Generates milestone achievement maps
└── difficulty_chart.py       # Generates difficulty progression charts
```

## What These Files Do

### 1. velocity_calculator.py
- Loads session data from `data/sessions/`
- Calculates learning velocity (improvement per session)
- Tracks performance trends per module
- Provides data for predictions

### 2. velocity_dashboard.py
- Creates 3-row dashboard:
  - **Top**: Score sparklines per module
  - **Middle**: Velocity bar chart (improvement rate)
  - **Bottom**: Radar chart of current skills
- Saves to: `data/reports/{child_id}_velocity.png`

### 3. milestone_map.py
- Visualizes milestone achievements
- Shows badges earned
- Tracks progress toward goals
- Saves to: `data/reports/{child_id}_milestones.png`

### 4. difficulty_chart.py
- Shows difficulty adaptation over time
- Tracks how difficulty changes based on performance
- Saves to: `data/reports/{child_id}_difficulty.png`

## How to Generate Reports

### Method 1: Via Main Launcher (Easiest)
1. Run: `python main.py`
2. Select a child profile
3. Click the "Dashboard" button (bottom-right)
4. Reports will be generated and folder will open automatically

### Method 2: Via Test Script
```bash
python test_dashboard_crash.py
```

### Method 3: Directly (Advanced)
```python
from analytics.velocity_dashboard import plot_velocity_dashboard
from analytics.milestone_map import plot_milestone_map
from analytics.difficulty_chart import plot_difficulty_history

# Generate for a specific child
child_id = "909be94e"  # or any child ID from data/sessions/

plot_velocity_dashboard(child_id, save_path=f"data/reports/{child_id}_velocity.png")
plot_milestone_map(child_id, save_path=f"data/reports/{child_id}_milestones.png")
plot_difficulty_history(child_id, "grab_sort", save_path=f"data/reports/{child_id}_difficulty.png")
```

## Output Location

All generated reports are saved to:
```
data/reports/
├── {child_id}_velocity.png      # Learning velocity dashboard
├── {child_id}_milestones.png    # Milestone achievements
└── {child_id}_difficulty.png    # Difficulty progression
```

## Requirements

The analytics system requires:
- **matplotlib**: For chart generation
- **Session data**: Files in `data/sessions/`
- **Child profiles**: At least one child with session history

Install matplotlib if needed:
```bash
pip install matplotlib
```

## Troubleshooting

### "This folder is empty"
This is normal! The folder will be populated when you:
1. Play some games (generates session data)
2. Click "Dashboard" button in main launcher
3. Reports are generated on-demand

### "No data yet"
If charts show "No data yet":
- Play at least 2-3 game sessions per module
- Each game saves data to `data/sessions/`
- Dashboard needs this data to generate charts

### Dashboard crashes
- Check if matplotlib is installed: `pip install matplotlib`
- See `DASHBOARD_FIX_SUMMARY.md` for troubleshooting
- Run `test_dashboard_crash.py` to diagnose issues

## Example Workflow

1. **Play games**: Complete 2-3 sessions of each module
2. **Generate dashboard**: Click "Dashboard" button
3. **View reports**: Check `data/reports/` folder
4. **Analyze**: Review velocity, milestones, and difficulty charts

## Data Flow

```
Game Session
    ↓
data/sessions/{session_file}.json
    ↓
analytics/velocity_calculator.py (processes data)
    ↓
analytics/*_dashboard.py (generates charts)
    ↓
data/reports/{child_id}_*.png (saved images)
```

## Next Steps

To see the analytics in action:
1. Run: `python main.py`
2. Select a child (e.g., "909be94e" or "96ec23bc")
3. Click "Dashboard" button
4. Check `data/reports/` folder for generated images

The analytics system is fully functional and ready to use!
