# Implementation Tasks: Remaining Game Modules

## Overview
Implementation of three educational game modules: Grab & Sort (classification), Who's That? (deduction), and Pose Matching (gross motor). Each module follows the established architecture pattern with Pygame UI and metrics tracking.

---

## Task 1: Implement Grab & Sort Module

### 1.1 Create Core Game Structure
- [ ] Create `modules/grab_sort/grab_sort_game.py` with module docstring
- [ ] Implement `run(child_id: str) -> dict` entry point function
- [ ] Create `GrabSortGame` class with `__init__` and `run()` methods
- [ ] Initialize Pygame window (1024×768) with theme constants
- [ ] Set up font loading with fallback families (Comic Sans MS, Arial Rounded MT Bold, Arial, Segoe UI)
- [ ] Implement gradient background rendering (BG_TOP to BG_BOT)

### 1.2 Implement Data Classes
- [ ] Create `SortableObject` class with properties: name, category, color, rect, dragging state
- [ ] Implement `SortableObject.update_position()` for drag movement
- [ ] Implement `SortableObject.check_collision()` for bin overlap detection
- [ ] Create `CategoryBin` class with properties: category, rect, color
- [ ] Implement `CategoryBin.accepts()` to validate object-bin matching
- [ ] Implement `CategoryBin.animate_feedback()` for green flash (correct) and red shake (incorrect)

### 1.3 Implement Round Management
- [ ] Create `setup_round()` method to generate round data (3 objects, 2-3 bins)
- [ ] Define category data: colors (red/blue/green), animals/plants, shapes (circle/square/triangle), food groups
- [ ] Implement object spawning at top of screen with random positions
- [ ] Implement bin positioning at bottom of screen (evenly spaced)
- [ ] Ensure each object's category matches at least one bin (correctness property P2)

### 1.4 Implement Drag-and-Drop Interaction
- [ ] Implement `start_drag()` to detect object click and begin dragging
- [ ] Implement `update_drag()` to move object with mouse cursor
- [ ] Implement `end_drag()` to check bin collision and validate placement
- [ ] Add visual feedback: object follows cursor, bins highlight on hover
- [ ] Handle incorrect placement: return object to spawn point with animation

### 1.5 Implement Game Loop and Metrics
- [ ] Create main game loop with state management (READY, PLAYING, FEEDBACK, GAME_OVER)
- [ ] Implement HUD display: score, round number, objects remaining
- [ ] Track metrics: objects_sorted, correct, wrong_bins, accuracy, avg_time
- [ ] Implement 10-round progression with category rotation
- [ ] Create game over screen with final statistics
- [ ] Return metrics dict with all required keys

### 1.6 Testing and Validation
- [ ] Test standalone execution: `python -c "from modules.grab_sort.grab_sort_game import run; run('test')"`
- [ ] Verify correctness properties P1-P5 (round structure, object-bin matching, accuracy calculation)
- [ ] Test drag-and-drop edge cases (release outside bins, rapid clicking)
- [ ] Verify metrics dict format matches specification
- [ ] Test ESC key and window close for clean exit

---

## Task 2: Implement Who's That? Module

### 2.1 Create Core Game Structure
- [ ] Create `modules/whos_that/whos_that_game.py` with module docstring
- [ ] Implement `run(child_id: str) -> dict` entry point function
- [ ] Create `WhosThatGame` class with `__init__` and `run()` methods
- [ ] Initialize Pygame window (1024×768) with theme constants
- [ ] Set up font loading with fallback families
- [ ] Implement gradient background rendering

### 2.2 Implement Data Classes
- [ ] Create `Riddle` class with properties: answer, clues dict (habitat/sound/feature), options list, clues_revealed
- [ ] Implement `Riddle.reveal_clue()` to show specific clue text
- [ ] Implement `Riddle.calculate_stars()` based on clues used (1 clue=3★, 2 clues=2★, 3 clues=1★)
- [ ] Create `AnswerCard` class with properties: text, rect, emoji
- [ ] Implement `AnswerCard.draw()` to render card with emoji and label

### 2.3 Create Riddle Content
- [ ] Define 20 built-in riddles as embedded data (animals, fruits, community helpers)
- [ ] Each riddle: answer string, 3 clues (habitat/sound/feature), 4 options (including correct answer)
- [ ] Example riddles: elephant (trunk, trumpet sound), apple (grows on trees, crunchy), firefighter (helps people, wears helmet)
- [ ] Ensure answer is always in options list (correctness property P8)
- [ ] Randomize option order for each riddle

### 2.4 Implement Game UI Components
- [ ] Draw mystery silhouette (dark filled rectangle) at top center
- [ ] Create 3 clue buttons (habitat, sound, feature) below silhouette
- [ ] Implement clue button click handling and clue text display
- [ ] Create 4 answer cards at bottom with emoji icons and labels
- [ ] Implement answer card hover effects (scale up, border highlight)

### 2.5 Implement Game Logic
- [ ] Create main game loop with state management (READY, PLAYING, FEEDBACK, GAME_OVER)
- [ ] Implement clue reveal logic: track clues_revealed, prevent duplicate reveals
- [ ] Implement answer validation: check if selected option matches riddle.answer
- [ ] Calculate stars based on clues used (correctness property P7)
- [ ] Show feedback screen: correct/incorrect message, explanation, stars earned
- [ ] Implement HUD: score, riddle progress, current stars

### 2.6 Implement Metrics and Completion
- [ ] Track metrics: riddles_solved, riddles_attempted, total_clues_used, total_stars
- [ ] Calculate avg_clues_used and accuracy
- [ ] Create game over screen with final statistics and star rating
- [ ] Return metrics dict with all required keys
- [ ] Ensure 1 ≤ avg_clues ≤ 3 (correctness property P10)

### 2.7 Testing and Validation
- [ ] Test standalone execution: `python -c "from modules.whos_that.whos_that_game import run; run('test')"`
- [ ] Verify correctness properties P6-P10 (clue progression, star calculation, answer validation)
- [ ] Test edge case: attempt to answer before revealing any clues (should be disabled)
- [ ] Verify clue uniqueness: each clue can only be revealed once per riddle
- [ ] Test metrics dict format matches specification

---

## Task 3: Implement Pose Matching Module

### 3.1 Create Core Game Structure
- [ ] Create `modules/pose_matching/pose_game.py` with module docstring
- [ ] Implement `run(child_id: str) -> dict` entry point function
- [ ] Create `PoseGame` class with `__init__` and `run()` methods
- [ ] Initialize Pygame window (1024×768) with theme constants
- [ ] Set up font loading with fallback families
- [ ] Implement split-screen layout: left = target pose, right = camera feed

### 3.2 Implement Camera and Pose Detection
- [ ] Implement `_init_camera()` to initialize webcam with OpenCV
- [ ] Import and initialize existing `PoseComparator` from `modules/pose_matching/pose_comparator.py`
- [ ] Implement camera frame capture and BGR to RGB conversion
- [ ] Handle camera initialization failure: log warning and switch to fallback mode
- [ ] Implement `release_camera()` to properly clean up resources

### 3.3 Create Pose Data and Classes
- [ ] Define 8 built-in target poses as embedded data (Star Jump, Tree Pose, Arms Up, T-Pose, etc.)
- [ ] Each pose: name, description, target landmark data (12 normalized keypoints)
- [ ] Create `PoseRound` class with properties: pose_name, target_landmarks, max_similarity, success
- [ ] Implement `PoseRound.update_similarity()` using PoseComparator
- [ ] Implement `PoseRound.is_success()` to check if similarity ≥ 82%

### 3.4 Implement Pose Comparison Logic
- [ ] Extract live landmarks from camera frame using PoseComparator
- [ ] Calculate cosine similarity between live and target poses
- [ ] Normalize landmarks relative to body size (shoulder width as scale factor)
- [ ] Ensure similarity score in range [0.0, 1.0] (correctness property P11)
- [ ] Track max_similarity for each pose attempt

### 3.5 Implement UI Components
- [ ] Draw target pose description and stick-figure diagram on left side
- [ ] Display live camera feed on right side with landmark overlay
- [ ] Create `SimilarityMeter` class to show real-time matching progress
- [ ] Implement meter with color gradient: red (0-50%), yellow (50-80%), green (80-100%)
- [ ] Show success feedback when similarity ≥ 82%

### 3.6 Implement Fallback Quiz Mode
- [ ] Create `_fallback_quiz_mode()` method for camera-unavailable scenario
- [ ] Display 4 pose images (drawn programmatically with stick figures)
- [ ] Show pose description and ask child to select matching image
- [ ] Track quiz_mode_accuracy instead of similarity scores
- [ ] Return modified metrics dict for quiz mode

### 3.7 Implement Game Loop and Metrics
- [ ] Create main game loop with state management (READY, PLAYING, SUCCESS, GAME_OVER)
- [ ] Implement 8-pose progression (one per target pose)
- [ ] Track metrics: poses_attempted, poses_matched, avg_similarity, best_similarity
- [ ] Implement 30-second timeout per pose attempt
- [ ] Handle no pose detected: show "Can't see you!" message, pause timeout
- [ ] Create game over screen with final statistics

### 3.8 Testing and Validation
- [ ] Test standalone execution: `python -c "from modules.pose_matching.pose_game import run; run('test')"`
- [ ] Verify correctness properties P11-P15 (similarity range, match threshold, landmark count)
- [ ] Test camera initialization failure and fallback to quiz mode
- [ ] Test pose detection failure handling (no person in frame)
- [ ] Verify best_similarity monotonicity (P15): never decreases during game
- [ ] Test metrics dict format matches specification

---

## Task 4: Integration and Final Testing

### 4.1 Launcher Integration
- [ ] Verify all three modules are callable from launcher via `run(child_id)` entry point
- [ ] Test module selection from launcher menu
- [ ] Verify metrics are properly returned to launcher
- [ ] Test session logging integration for all three modules

### 4.2 Cross-Module Consistency
- [ ] Verify all modules use consistent theme colors and fonts
- [ ] Ensure all modules handle ESC key and window close consistently
- [ ] Verify all metrics dicts include required keys: score, accuracy, duration_seconds
- [ ] Test all modules return cleanly to launcher without crashes

### 4.3 Performance and Polish
- [ ] Verify all modules run at 60 FPS without lag
- [ ] Test memory cleanup: no leaks after multiple game sessions
- [ ] Verify camera resources are properly released (Pose Matching)
- [ ] Test all animations are smooth (drag, feedback, transitions)

### 4.4 Documentation and Completion
- [ ] Add usage examples to each module's docstring
- [ ] Verify all correctness properties (P1-P15) are satisfied
- [ ] Update implementation_plan.md to mark modules as complete
- [ ] Create summary of metrics returned by each module

---

## Acceptance Criteria

### Grab & Sort Module
- ✓ Runs standalone and from launcher
- ✓ 10 rounds with 3 objects each, category rotation
- ✓ Drag-and-drop works smoothly with visual feedback
- ✓ Returns metrics: objects_sorted, correct, wrong_bins, accuracy, avg_time
- ✓ Correctness properties P1-P5 validated

### Who's That? Module
- ✓ Runs standalone and from launcher
- ✓ 20 riddles with progressive clue reveal
- ✓ Star rating based on clues used (1-3 stars)
- ✓ Returns metrics: riddles_solved, avg_clues_used, accuracy, total_stars
- ✓ Correctness properties P6-P10 validated

### Pose Matching Module
- ✓ Runs standalone and from launcher
- ✓ Camera-based pose matching with real-time similarity
- ✓ Fallback quiz mode if camera unavailable
- ✓ Returns metrics: poses_attempted, poses_matched, avg_similarity, best_similarity
- ✓ Correctness properties P11-P15 validated

### Overall Integration
- ✓ All modules integrate with launcher
- ✓ Consistent UI theme and interaction patterns
- ✓ Clean resource management and exit handling
- ✓ Complete implementation_plan.md checklist
