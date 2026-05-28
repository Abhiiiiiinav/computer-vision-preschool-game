# Implementation Plan — 6 Game Modules

## Architecture

All modules share a common pattern:
- **Entry point:** [run(child_id: str) → dict](file:///c:/Users/abhin/OneDrive/Documents/MY%20Coding%20Space/Learning%20Topics/Smart_Learning_system_for%20Early%20Education/src/ui/game_window.py#1803-1842) in each module's game file
- **UI:** Pygame window (1024×768), consistent fonts/colors with launcher theme
- **Return:** Metrics dict (`score`, `accuracy`, `duration`, `rounds_played`, etc.)
- **No external assets required** — all content generated programmatically or embedded as data

### Shared Module Base Pattern
```python
def run(child_id: str) -> dict:
    game = ModuleGame(child_id)
    metrics = game.run()   # blocking Pygame loop
    return metrics or {}
```

---

## Module 2 — Pose Matching (`pose_game.py`)

**Game:** "Mirror Monkey" — target pose shown, child mirrors via camera, real-time similarity bar.

#### [NEW] `modules/pose_matching/pose_game.py`
- Pygame window with split layout: left = target pose description, right = live camera feed
- Uses existing [PoseComparator](file:///c:/Users/abhin/OneDrive/Documents/MY%20Coding%20Space/Learning%20Topics/Smart_Learning_system_for%20Early%20Education/modules/pose_matching/pose_comparator.py#55-272) for landmark extraction + cosine similarity
- Each round: show pose name + stick-figure diagram → child holds pose → similarity meter fills → ≥82% = success
- 8 built-in poses defined as embedded data (no JSON files needed)
- Metrics: `poses_attempted`, `poses_matched`, `avg_similarity`, `best_similarity`

> [!IMPORTANT]
> Requires `mediapipe` and a webcam. Falls back to a "pose quiz" mode (pick correct pose image) if camera unavailable.

---

## Module 3 — Empathy Training (`empathy_game.py`)

**Game:** "Story Rescue" — scenario + emotion multiple-choice, with animated character feedback.

#### [NEW] `modules/empathy_training/empathy_game.py`
- Show scenario text (e.g., "A friend shares their toy with you")
- 4 emotion option cards (happy, sad, angry, surprised) rendered as colored circles with emoji-style faces
- Click correct emotion → character smiles + green glow + points
- Click wrong → character looks more upset + encouragement text
- 15 built-in scenarios with correct emotions in embedded data
- Progressive difficulty: basic emotions → mixed emotions → body signals
- Metrics: `scenarios_completed`, [correct](file:///c:/Users/abhin/OneDrive/Documents/MY%20Coding%20Space/Learning%20Topics/Smart_Learning_system_for%20Early%20Education/src/ui/game_window.py#1635-1644), `accuracy`, `avg_time`

---

## Module 4 — Memory Game (`memory_game.py`)

**Game:** "Growing Grid" — classic card-flip matching, grid grows from 2×2 → 3×2 → 4×3.

#### [NEW] `modules/memory_game/memory_game.py`
- Cards rendered as colored rectangles with emoji symbols (animals, fruits, shapes)
- Flip animation (card width shrinks to 0, then expands showing face)
- Match logic: flip 2 cards → if match, stay revealed + points → if not, flip back after 1s
- Adaptive grid: starts 2×2 (2 pairs), grows on completion up to 4×3 (6 pairs)
- 20 card face types defined as emoji + color pairs
- Metrics: `pairs_found`, `total_flips`, `levels_completed`, `accuracy`

---

## Module 5 — Reading (`reading_game.py`)

**Game:** "Word Builder" — drag letter tiles into correct order to spell a word.

#### [NEW] `modules/reading/reading_game.py`
- Show an image hint (drawn programmatically — colored shape/emoji) + audio cue via `pyttsx3` or fallback
- Scrambled letter tiles at bottom, empty slots at top
- Click a tile to place in next empty slot, click placed tile to return it
- Word completes → celebration animation + read-aloud + points
- 30 built-in CVC/CVCV words (cat, dog, sun, fish, etc.) with difficulty tiers
- Metrics: `words_completed`, `attempts`, `accuracy`, `avg_time`

---

## Module 6 — Grab & Sort (`grab_sort_game.py`)

**Game:** "Drag & Sort" — drag objects into correct category bins.

#### [NEW] `modules/grab_sort/grab_sort_game.py`
- 2–3 category bins at bottom (e.g., "Fruits" / "Animals" / "Vehicles")
- Objects appear at top as colored shapes with labels
- Click-drag to correct bin → green flash + points → wrong bin → red shake + return
- 10 rounds per session, 3 objects per round
- Categories rotate: colors, animals/plants, shapes, food groups
- Metrics: `objects_sorted`, [correct](file:///c:/Users/abhin/OneDrive/Documents/MY%20Coding%20Space/Learning%20Topics/Smart_Learning_system_for%20Early%20Education/src/ui/game_window.py#1635-1644), `wrong_bins`, `accuracy`, `avg_time`

---

## Module 7 — Who's That? (`whos_that_game.py`)

**Game:** "Clue Conductor" — progressive clues reveal a mystery object, child guesses from options.

#### [NEW] `modules/whos_that/whos_that_game.py`
- Mystery object starts as a dark silhouette (filled rectangle)
- 3 clue buttons (habitat, sound, feature) — each click reveals one clue text
- 4 answer options as image cards (drawn programmatically with emoji + label)
- Fewer clues used = more points (3★ = guess with 1 clue, 1★ = all 3 clues)
- 20 built-in riddles (animals, fruits, community helpers) in embedded data
- Metrics: `riddles_solved`, `avg_clues_used`, `accuracy`, `total_stars`

---

## Implementation Order

| Step | Module | File | Est. Lines |
|------|--------|------|-----------|
| 1 | Memory Game | `modules/memory_game/memory_game.py` | ~400 |
| 2 | Empathy Training | `modules/empathy_training/empathy_game.py` | ~350 |
| 3 | Reading | `modules/reading/reading_game.py` | ~400 |
| 4 | Grab & Sort | `modules/grab_sort/grab_sort_game.py` | ~350 |
| 5 | Who's That? | `modules/whos_that/whos_that_game.py` | ~350 |
| 6 | Pose Matching | `modules/pose_matching/pose_game.py` | ~450 |

> Pose Matching last because it requires camera + mediapipe, harder to test.

## Verification

- Each module runs standalone: `python -c "from modules.X.X_game import run; run('test')"`
- Launcher correctly dispatches to each module (no more "Coming Soon" overlay)
- Each [run()](file:///c:/Users/abhin/OneDrive/Documents/MY%20Coding%20Space/Learning%20Topics/Smart_Learning_system_for%20Early%20Education/src/ui/game_window.py#1803-1842) returns a valid metrics dict
- ESC/window close returns cleanly to launcher
