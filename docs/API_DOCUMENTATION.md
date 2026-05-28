# Smart Learning System — API Documentation
### Interactive Vision-Based Educational Game System

> **Auto-generated** — Detailed function-level documentation for every module.

---

## Table of Contents

1. [Camera Module](#1-camera-module)
2. [Detection Module](#2-detection-module)
3. [Calibration Module](#3-calibration-module)
4. [Game Logic Module](#4-game-logic-module)
5. [UI Module](#5-ui-module)
6. [Configuration](#6-configuration)
7. [Tools](#7-tools)
8. [Main Entry Point](#8-main-entry-point)
9. [Modules Package](#9-modules-package)
10. [Launcher](#10-launcher)

---

## 1. Camera Module

### `src/camera/camera_manager.py`

#### Class: `CameraManager`

Manages webcam initialization, threaded frame capture, FPS tracking, and error recovery with multi-backend fallback on Windows.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(camera_id=0, width=1280, height=720, fps=30, threaded=True)` | Initialize camera manager. Automatically calls `_initialize()` to open the camera. |
| `_open_camera_with_timeout` | `(camera_id, backend_id, timeout=5.0) → Optional[VideoCapture]` | Attempts to open a camera in a background thread with a timeout. Returns `VideoCapture` if successful within timeout, `None` if timed out or failed. Used for MSMF backend which can hang. |
| `_initialize` | `(retries=2, delay=1.0)` | Open the camera with retry logic. On Windows, tries DirectShow → MSMF → Auto backends. DirectShow opens directly on the main thread (COM requirement), MSMF uses `_open_camera_with_timeout` to prevent hangs. Performs warmup reads and detects resolution from actual frames. Raises `RuntimeError` if all attempts fail. |
| `_capture_loop` | `()` | Background thread loop that continuously reads frames from the camera into a thread-safe buffer. Only active when `threaded=True`. |
| `read_frame` | `() → Optional[np.ndarray]` | Returns the latest camera frame as a BGR NumPy array. In threaded mode, returns a thread-safe copy. Returns `None` if capture failed. Updates FPS counter every 30 frames. |
| `get_fps` | `() → float` | Returns the current measured frames-per-second. |
| `get_frame_count` | `() → int` | Returns the total number of frames captured since initialization. |
| `get_uptime` | `() → float` | Returns camera uptime in seconds since initialization. |
| `get_resolution` | `() → Tuple[int, int]` | Returns the actual capture resolution as `(width, height)`. |
| `is_opened` | `() → bool` | Returns `True` if the underlying `VideoCapture` is still open. |
| `release` | `()` | Stops the capture thread (if threaded), releases the camera, and prints session statistics. |

---

## 2. Detection Module

### `src/detection/detection_module.py`

#### Class: `DetectionModule`

Core ball detection using HSV color segmentation following the Enhanced Ball Tracking System design. Implements a complete pipeline: BGR→HSV conversion, color thresholding, morphological operations, contour detection, and centroid calculation.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(hsv_lower, hsv_upper, min_contour_area)` | Initialize with HSV thresholds (numpy arrays [H,S,V]) and minimum contour area. Creates a 3×3 morphological kernel. |
| `detect` | `(frame) → DetectionResult` | Full detection pipeline: converts BGR to HSV, applies color threshold with `cv2.inRange`, performs erosion (2 iterations) then dilation (2 iterations), finds contours with `RETR_EXTERNAL`, filters by min area, selects largest contour, calculates centroid using `cv2.moments`. Returns `DetectionResult` with centroid `(x,y)` or `None`, contour area, and processing time in ms. Performance target: <15ms per frame. |
| `update_hsv_range` | `(hsv_lower, hsv_upper)` | Updates HSV color range thresholds at runtime for dynamic calibration without recreating the module instance. |

---

### `src/detection/ball_detector.py`

#### Class: `BallDetector`

Detects a single colored ball in video frames using HSV color segmentation, morphological filtering, and contour analysis.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(active_color="red", min_contour_area=500, blur_kernel=(11,11))` | Initialize detector with pre-configured HSV ranges for red (dual-range: 0–10 and 170–180), green, blue, and yellow. Creates a 5×5 morphological kernel. |
| `preprocess` | `(frame) → np.ndarray` | Applies Gaussian blur and converts BGR frame to HSV color space. |
| `create_mask` | `(hsv, color=None) → np.ndarray` | Creates a binary mask for the specified color from an HSV frame. Red uses two HSV ranges (0–10 and 170–180) combined with bitwise OR. Applies morphological erosion (2 iterations) + dilation (2 iterations) to clean noise. Raises `ValueError` for unknown colors. |
| `_find_ball` | `(mask) → Optional[Tuple[centroid, radius, contour]]` | Private. Finds the largest valid contour in the mask above `min_contour_area`. Returns `(centroid, radius, contour)` using `cv2.minEnclosingCircle`. Returns `None` if no valid contour found. |
| `detect` | `(frame) → Optional[Tuple[centroid, radius, contour]]` | Full detection pipeline: `preprocess → create_mask → _find_ball`. Single call for most use cases. |
| `detect_with_debug` | `(frame) → Tuple[result, mask, hsv]` | Same as `detect()` but also returns the binary mask and HSV frame for debugging/visualization. |
| `draw_detection` | `(frame, centroid, radius) → np.ndarray` | Draws a circle (color from `COLOR_BGR[active_color]`) around the detected ball, a filled center dot, and a coordinate label. Draws directly on the frame. |
| `set_color` | `(color: str)` | Changes the active detection color. Accepts any color name present in `color_ranges`. |
| `update_range` | `(color, lower, upper)` | Replaces the HSV range for a color with a single `(lower, upper)` tuple pair. Can also add new custom colors. |

---

### `src/detection/ball_tracker.py`

#### Class: `BallTracker`

Tracks a detected ball across consecutive frames with position smoothing, velocity calculation, trajectory history, and occlusion tolerance.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(buffer_size=64, smoothing_window=7, max_distance=200.0, occlusion_tolerance=15)` | Initialize tracker. `max_distance` is the max pixel jump between frames to consider the same object. `occlusion_tolerance` is frames to keep tracking despite lost detection. |
| `update` | `(centroid: Optional[Tuple]) → Optional[Tuple[int,int]]` | Core update method. If `centroid` is provided, applies distance check, moving-average smoothing, velocity calculation, and appends to trajectory. If `None`, increments lost counter; returns last known position within tolerance, or `None` if tracking is lost. |
| `get_velocity` | `() → float` | Returns current velocity in pixels/second. |
| `get_velocity_pxframe` | `() → float` | Returns approximate velocity in pixels/frame (Euclidean distance between last two positions). |
| `get_position` | `() → Optional[Tuple[int,int]]` | Returns current smoothed position, or `None`. |
| `get_trajectory` | `() → List[Tuple[int,int]]` | Returns full trajectory as a list of `(x, y)` points (max `buffer_size` entries). |
| `is_tracking` | `() → bool` | Returns `True` if currently tracking a ball. |
| `get_frames_lost` | `() → int` | Returns count of consecutive frames without detection. |
| `reset` | `()` | Clears trajectory, positions, velocity, and tracking state. |
| `draw_trajectory` | `(frame, color=(0,255,255), thickness=2) → np.ndarray` | Draws a fading trajectory trail on the frame. Older segments are drawn thinner. Returns a copy. |
| `_smooth_position` | `() → Tuple[int,int]` | Computes moving average of the last `smoothing_window` raw positions. |
| `_distance` | `(p1, p2) → float` | Static method — Euclidean distance between two `(x, y)` points. |

---

### `src/detection/impact_detector.py`

#### Enum: `DetectionState`

State machine states: `WAITING`, `BALL_DETECTED`, `TRACKING`, `IMPACT`, `COOLDOWN`.

#### Class: `ImpactDetector`

Detects when a thrown ball hits a surface by analyzing velocity drops and sudden disappearances. Uses a state machine with debounce to prevent false triggers.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(moving_threshold=200.0, impact_velocity_drop=0.3, debounce_duration=0.5, min_tracking_frames=3)` | Initialize detector. A ball is "moving" above `moving_threshold` px/s. An impact is detected when velocity drops below `impact_velocity_drop` ratio of previous velocity. |
| `check` | `(velocity, position) → bool` | Main method called each frame. Returns `True` if a new impact was detected this frame. Handles state transitions: WAITING → TRACKING → IMPACT → COOLDOWN. Also triggers if ball was tracking and suddenly disappears. |
| `_trigger_impact` | `(position, timestamp)` | Records the impact event internally, enters COOLDOWN state, and appends to the events log. |
| `get_impact_position` | `() → Optional[Tuple[int,int]]` | Returns the `(x, y)` position of the last detected impact. |
| `get_impact_timestamp` | `() → float` | Returns the `time.monotonic()` timestamp of the last impact. |
| `get_state` | `() → DetectionState` | Returns the current state machine state. |
| `get_events` | `() → list` | Returns all logged impact events as a list of dicts with `position`, `timestamp`, and `velocity_before`. |
| `reset` | `()` | Resets state to WAITING, clears velocity and position data. |

---

### `src/detection/tracking_module.py`

#### Class: `TrackingModule`

Maintains ball trajectory history with position smoothing and velocity calculation. Uses a circular buffer for efficient memory management and auto-clears after prolonged detection loss.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(history_size=30, smoothing_window=5)` | Initialize with maximum trajectory buffer size and smoothing window for moving average. |
| `update` | `(position: Optional[Tuple[int,int]])` | Updates trajectory with new ball position. If `position` is `None`, increments null counter. Auto-clears trajectory after 10 consecutive null detections to reset tracking state. |
| `get_smoothed_position` | `() → Optional[Tuple[float,float]]` | Returns moving-average smoothed position using the last N positions (up to `smoothing_window`). Reduces jitter in position reporting. Returns `None` if trajectory is empty. |
| `get_velocity` | `() → Optional[Tuple[float,float]]` | Calculates velocity vector `(vx, vy)` in pixels per frame using the last 5 positions. Returns `None` if fewer than 5 positions available. Uses simple delta method: (last - first) / frames. |
| `get_trajectory` | `() → List[Tuple[int,int]]` | Returns the full trajectory history as a list of `(x, y)` positions. Maximum length is `history_size`. |
| `clear` | `()` | Clears trajectory buffer and resets null detection counter. |

---

## 3. Calibration Module

### `src/calibration/calibration_module.py`

#### Class: `CalibrationModule`

Manages camera-to-surface coordinate transformation using homography. Computes a 3×3 transformation matrix from 4+ point correspondences and applies it to map camera pixel coordinates to projected surface coordinates.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `()` | Initialize with no calibration data. Sets `_homography` to `None` and `_is_calibrated` to `False`. |
| `calibrate` | `(camera_points, surface_points) → bool` | Computes homography matrix from point correspondences using `cv2.findHomography`. Requires minimum 4 points in each list. Lists must have equal length. Returns `True` if successful, `False` otherwise. |
| `transform_point` | `(camera_point) → Tuple[float,float]` | Transforms a single camera coordinate `(x, y)` to surface coordinate using `cv2.perspectiveTransform`. Raises `RuntimeError` if not calibrated. Performance: <2ms per transformation. |
| `load_homography` | `(matrix: np.ndarray)` | Loads a pre-computed 3×3 homography matrix. Validates shape and sets calibration state. Pass `None` to clear calibration. |
| `get_homography` | `() → Optional[np.ndarray]` | Returns a copy of the current 3×3 homography matrix for persistence, or `None` if not calibrated. |
| `is_calibrated` | `() → bool` | Returns `True` if calibration data is available (either computed or loaded). |

---

## 3b. Calibration Module (Legacy)

### `src/calibration/calibration_manager.py`

#### Class: `CalibrationManager`

Computes and manages the homography matrix that maps camera pixel coordinates to projection surface coordinates. Supports an interactive 4-point calibration wizard, coordinate transformation, save/load, and overlay drawing.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(save_dir="config", num_points=4)` | Initialize with save directory and number of calibration points (minimum 4). |
| `run_wizard` | `(frame, projection_width=800, projection_height=600) → bool` | Opens an interactive OpenCV window. User clicks 4 corners of the projection surface (TL, TR, BR, BL). Press `c` to compute, `r` to reset, `q` to cancel. Saves calibration on success. Returns `True` if calibration succeeded. |
| `compute_homography` | `() → bool` | Computes the 3×3 homography matrix from stored reference points using `cv2.findHomography` with RANSAC. Also computes the inverse matrix and reprojection error. |
| `set_manual_points` | `(camera_points, projection_points) → bool` | Sets reference points programmatically (without wizard) and computes homography. Used in tests and automated calibration. |
| `transform_point` | `(x, y) → Optional[Tuple[float,float]]` | Transforms a single camera coordinate to projection space using `cv2.perspectiveTransform`. Returns `None` if not calibrated. |
| `transform_points` | `(points) → List[Tuple]` | Batch-transforms a list of camera coordinates to projection space. |
| `inverse_transform_point` | `(px, py) → Optional[Tuple]` | Transforms projection space coordinates back to camera space. Used for drawing grid overlays on the camera feed. |
| `validate` | `(frame_width=1280, frame_height=720) → float` | Returns the mean reprojection error in pixels using the original reference points. |
| `save` | `() → str` | Saves the homography matrix and full calibration data (points, error) as `.npy` and `.npz` files. Returns the save path. |
| `load` | `() → bool` | Loads calibration from disk. Tries `.npz` (full data) first, then falls back to `.npy` (matrix only). Returns `True` if loaded. |
| `is_calibrated` | `() → bool` | Returns `True` if valid calibration data is available. |
| `get_homography` | `() → Optional[np.ndarray]` | Returns a copy of the 3×3 homography matrix, or `None`. |
| `get_reprojection_error` | `() → float` | Returns the mean reprojection error from the last calibration. |
| `get_reference_points` | `() → dict` | Returns `{"camera": [...], "projection": [...]}` reference point lists. |
| `draw_calibration_overlay` | `(frame, show_grid=True) → np.ndarray` | Draws reference points, connecting polygon, and optionally a 3×3 grid (inverse-projected) onto the camera frame. Shows reprojection error. |

---

### `src/calibration/grid_manager.py`

#### Class: `GridManager`

Manages a rectangular grid overlay for the game. Maps pixel coordinates to cell indices and provides drawing/highlighting functions.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(rows=3, cols=3, width=640, height=480, origin_x=0, origin_y=0, tolerance=0.1)` | Initialize grid with dimensions, origin offset, and boundary tolerance (fraction of cell size). |
| `get_cell` | `(x, y) → Optional[Tuple[int,int]]` | Maps a pixel coordinate to `(row, col)`. Returns `None` if out of grid bounds. Coordinates are relative to the grid origin. |
| `get_cell_id` | `(row, col) → int` | Converts `(row, col)` to a linear cell ID: `row * cols + col`. |
| `get_cell_center` | `(row, col) → Tuple[int,int]` | Returns the pixel center `(x, y)` of a given cell. |
| `is_boundary_hit` | `(x, y) → bool` | Returns `True` if the coordinate is near a cell boundary (within `tolerance` fraction of cell dimensions). |
| `get_nearest_cell` | `(x, y) → Tuple[int,int]` | Returns the `(row, col)` of the cell whose center is closest to `(x, y)`. Useful for resolving boundary hits. |
| `draw_grid` | `(frame, color, thickness, show_labels) → np.ndarray` | Draws grid lines and optional alphabetic cell labels (A, B, C...) on the frame. Returns a copy. |
| `highlight_cell` | `(frame, row, col, color, alpha) → np.ndarray` | Draws a semi-transparent colored rectangle over a specific cell. `alpha` controls opacity (0.0–1.0). |
| `resize` | `(rows, cols)` | Resizes the grid, recalculating cell dimensions. Width/height stay the same. |

---

## 4. Game Logic Module

### `src/game/question_engine.py`

#### Class: `QuestionEngine`

Loads quiz questions from JSON files, manages question order (shuffled), maps answer options to grid cells, and evaluates answers.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(questions_dir="assets/questions")` | Initialize with the questions directory path. |
| `load_questions` | `(category="all", difficulty=None, shuffle=True) → int` | Loads questions from JSON files. `"all"` loads all 4 categories. Optionally filters by difficulty and shuffles. Returns the number of questions loaded. |
| `get_next_question` | `() → Optional[Dict]` | Advances to and returns the next question dict. Returns `None` if no more questions. Each question has `id`, `question_text`, `options`, `correct_option`, `difficulty`, and `category`. |
| `get_current_question` | `() → Optional[Dict]` | Returns the current question without advancing the index. |
| `check_answer` | `(selected_option: int) → bool` | Returns `True` if the selected option index matches `correct_option`. |
| `get_correct_option` | `() → int` | Returns the correct option index for the current question. |
| `map_options_to_cells` | `(grid_rows=3, grid_cols=3) → Dict[int,int]` | Randomly distributes options across grid cells. Returns `{cell_id: option_index}` mapping. |
| `check_cell_answer` | `(cell_id: int) → Tuple[bool, int]` | Checks if the hit cell is correct. Returns `(is_correct, option_index)` or `(False, -1)` if invalid cell. |
| `get_progress` | `() → Dict` | Returns `{"current", "total", "remaining", "asked"}` progress stats. |
| `has_more` | `() → bool` | Returns `True` if more questions remain. |
| `get_total` | `() → int` | Returns total loaded question count. |
| `reset` | `()` | Resets index to start, clears asked set, re-shuffles questions. |

---

### `src/game/score_manager.py`

#### Class: `ScoreManager`

Tracks game scoring including base points, streak bonuses, time bonuses, and session history. Can export session data to CSV.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(points_correct=10, streak_bonus=5, time_bonus_threshold=5.0, time_bonus_points=3)` | Initialize scoring parameters. |
| `add_correct` | `(answer_time=0.0, question_id="") → int` | Records a correct answer. Calculates points: base + streak bonus (`5 × (streak-1)`) + time bonus (if answered faster than threshold). Appends to history. Returns total points earned. |
| `add_incorrect` | `(answer_time=0.0, question_id="")` | Records an incorrect answer. Resets streak to 0. Appends to history with 0 points. |
| `get_score` | `() → int` | Returns the current cumulative score. |
| `get_streak` | `() → int` | Returns the current consecutive correct streak. |
| `get_stats` | `() → Dict` | Returns comprehensive stats: `score`, `correct`, `incorrect`, `total`, `accuracy` (%), `streak`, `max_streak`, `avg_answer_time`, `session_duration`. |
| `save_session` | `(filepath="logs/", player_name="Player") → str` | Saves answer history to a timestamped CSV file and a summary text file. Returns the CSV path. |
| `reset` | `()` | Resets all scores, streaks, and history for a new session. |

---

## 5. UI Module

### `src/ui/feedback_renderer.py`

#### Class: `FeedbackRenderer`

OpenCV-based renderer for all game UI elements in simulation/camera modes. Draws questions, options, HUD, feedback animations, game-over screens, and pause overlays.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(width=800, height=600, font_scale=1.0)` | Initialize renderer dimensions and font scaling. |
| `create_canvas` | `() → np.ndarray` | Creates a blank dark canvas (dark gray). |
| `draw_gradient_bg` | `(frame) → np.ndarray` | Draws a subtle blue/gray vertical gradient background. |
| `draw_hud` | `(frame, question_num, total_questions, score, streak, difficulty) → np.ndarray` | Draws the top HUD bar with question counter, score (green), animated streak (pulsing gold), difficulty badge, and progress bar. |
| `draw_question` | `(frame, question_text, y_offset=100) → np.ndarray` | Draws question text with automatic word wrapping. |
| `draw_options_in_grid` | `(frame, options, cell_mapping, grid_manager) → np.ndarray` | Draws answer options inside grid cells. Supports color circles for color-type questions. Text is centered in each cell. |
| `draw_feedback` | `(frame, is_correct, cell, correct_cell, grid_manager, points_earned) → np.ndarray` | Draws animated answer feedback. Correct = green pulsing highlight + floating points. Incorrect = red highlight + shows correct cell in green + encouragement text. |
| `start_feedback` | `(is_correct: bool)` | Starts a feedback animation timer. |
| `is_feedback_active` | `(duration=2.0) → bool` | Returns `True` if feedback animation is still playing within the given duration. |
| `draw_game_over` | `(frame, stats) → np.ndarray` | Draws the game-over screen with gradient background, bouncing title, stats box (score, accuracy, streak, avg time, duration), and restart hint. |
| `draw_ready_screen` | `(frame, category, difficulty, total_questions) → np.ndarray` | Draws a "GET READY" splash screen with category, difficulty, question count, and pulsing "Press SPACE" hint. |
| `draw_pause_overlay` | `(frame) → np.ndarray` | Draws a 50% dark overlay with "PAUSED" text and resume hint. |
| `_wrap_text` | `(text, max_chars) → List[str]` | Static utility — wraps text into lines of maximum `max_chars` characters at word boundaries. |

---

### `src/ui/audio_manager.py`

#### Class: `AudioManager`

Manages game sound effects using Pygame mixer with graceful fallback. Generates sine-wave beeps if sound files aren't available.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(sounds_dir="assets/sounds", volume=0.7, enabled=True)` | Initialize and attempt to start Pygame mixer. |
| `_init_mixer` | `()` | Initializes Pygame mixer (22050 Hz, 16-bit, stereo). Falls back gracefully if Pygame unavailable. |
| `_load_sounds` | `()` | Loads `correct.wav`, `incorrect.wav`, `game_start.wav`, `game_end.wav` from the sounds directory. Falls back to generated beeps if files missing. |
| `_generate_beep` | `(sound_type) → Optional[Sound]` | Generates a synthetic sine-wave beep as fallback. Correct = rising cheerful tone (880 Hz). Incorrect = gentle descending tone (220 Hz). Returns a Pygame Sound object. |
| `_play` | `(sound_key)` | Internal method to play a sound by its key name. Silently fails if disabled or unavailable. |
| `play_correct` | `()` | Plays the correct answer sound. |
| `play_incorrect` | `()` | Plays the incorrect answer sound. |
| `play_game_start` | `()` | Plays the game start jingle. |
| `play_game_end` | `()` | Plays the game end sound. |
| `set_volume` | `(volume: float)` | Sets volume for all loaded sounds. Clamped to 0.0–1.0. |
| `toggle_mute` | `() → bool` | Toggles audio on/off. Returns the new enabled state. |
| `is_available` | `() → bool` | Returns `True` if Pygame mixer initialized successfully. |
| `cleanup` | `()` | Shuts down Pygame mixer and releases audio resources. |

---

### `src/ui/game_window.py`

#### Class: `GameState`

String constants for game states: `READY`, `PLAYING`, `FEEDBACK`, `PAUSED`, `ENDED`.

#### Class: `FloatingText`

Animated text particle that floats upward and fades out (used for "+10 points" pop-ups).

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(text, x, y, color, font)` | Create a floating text at position `(x, y)`. |
| `update` | `() → bool` | Moves text upward based on elapsed time. Returns `False` when animation completes. |
| `draw` | `(surface)` | Renders the text with alpha fade onto a Pygame surface. |

#### Class: `PygameGameWindow`

The main Pygame-based game window. Integrates `QuestionEngine`, `ScoreManager`, and `AudioManager` into a full interactive educational game with a 3×3 grid, bullseye targets, precision scoring, and animated feedback.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(category="all", difficulty="medium", num_questions=10, audio_enabled=True)` | Initialize game settings and state variables. |
| `_init_pygame` | `()` | Initializes Pygame display (1024×768), loads fonts, creates `QuestionEngine`, `ScoreManager`, and `AudioManager`. |
| `_init_fonts` | `()` | Initializes fonts using the family chain from `Fonts.FAMILIES` (Comic Sans MS → Arial Rounded → Arial → Segoe UI). |
| `_compute_grid` | `(num_options=3)` | Computes the 3×3 grid cell `Rect` objects based on layout constants. |
| `_load_next_question` | `()` | Advances to the next question, randomizes option-to-cell mapping, and resets per-question state. Transitions to ENDED if no more questions. |
| `_draw_background` | `()` | Draws a vertical gradient background (navy blue). |
| `_draw_hud` | `()` | Draws the HUD bar with score (gold), question progress (center), streak (orange, right), and difficulty badge. |
| `_draw_question_bar` | `()` | Draws the question text in a rounded dark rectangle below the HUD. |
| `_draw_cells` | `()` | Draws all 9 grid cells. Active cells (with options) show the option content, bullseye target, and hover effects. Empty cells are dimmed. Feedback state colors cells green/red. |
| `_draw_option_content` | `(option, rect, cell_idx)` | Draws option text, bullseye target rings, and optional colored circle (for color questions) inside a cell. |
| `_draw_target` | `(rect)` | Draws a bullseye target: 3 concentric rings (outer 50%, mid 75%, center 100%) plus crosshair lines. |
| `_draw_progress_bar` | `()` | Draws a rounded progress bar at the bottom showing `current/total` questions. |
| `_draw_floating_texts` | `()` | Updates and draws all active floating text particles. Removes expired ones. |
| `_draw_ready_screen` | `()` | Draws the splash screen: bouncing "Smart Learning" title, category/difficulty info, question count, pulsing "Press SPACE" hint, and controls. |
| `_draw_game_screen` | `()` | Draws the full playing screen: background + HUD + question bar + grid cells + progress bar + floating texts. |
| `_draw_pause_overlay` | `()` | Draws a dark semi-transparent overlay with "PAUSED" and resume hint. |
| `_draw_game_over` | `()` | Draws game-over stats with star rating (1–3 stars based on accuracy), all session stats, and restart/quit hints. |
| `_pulse_color` | `(base, bright) → tuple` | Returns a color that oscillates between `base` and `bright` using a sine wave. |
| `_get_cell_at_pos` | `(pos) → int` | Returns the cell index at mouse position, or `-1`. |
| `_find_correct_cell` | `() → int` | Returns the cell index containing the correct answer option. |
| `_handle_events` | `()` | Processes all Pygame events: quit, keyboard shortcuts, mouse hover, and mouse clicks. |
| `_handle_key` | `(key)` | Handles keyboard: Q/Escape=quit, SPACE=start, P=pause/resume, R=restart, M=mute. |
| `_answer_selected` | `(cell_idx, click_pos)` | Processes a cell click: calculates precision score based on distance from cell center, applies scoring (with precision multiplier), triggers audio and floating text feedback. |
| `_calc_precision` | `(cell_idx, click_pos) → float` | Calculates hit precision from 1.0 (dead center) to 0.5 (cell edge) using linear interpolation of distance. |
| `_restart_game` | `()` | Resets question engine, score manager, and floating texts. Returns to READY state. |
| `_update` | `()` | Per-frame update. In FEEDBACK state, waits for animation duration then loads next question. |
| `run` | `()` | Main game loop: initializes Pygame, runs 60 FPS loop (event → update → draw → flip), saves session on exit. |

---

### `src/ui/theme.py`

Design token classes — no methods, only constants. Used by `PygameGameWindow`.

#### Class: `Colors`

Child-friendly RGB color palette with 40+ named colors organized into backgrounds, UI elements, grid cells, feedback, accents, targets, and a `COLOR_MAP` dict mapping color names (Red, Blue, etc.) to RGB tuples for color-category questions.

#### Class: `Layout`

Screen dimensions and positioning constants: window size (1024×768), HUD height, question bar position, grid bounds (170–700px), cell padding/radius, progress bar, and screen-specific Y coordinates (ready, game-over).

#### Class: `Fonts`

Font families (tried in order: Comic Sans MS, Arial Rounded MT Bold, Arial, Segoe UI) and 10 font size constants ranging from 20px (small) to 64px (game-over title).

#### Class: `Anim`

Animation timing constants: feedback duration (1.8s), flash speed (6 pulses/s), float distance (80px), hover grow (4px), bounce speed/amplitude, etc.

---

## 6. Configuration

### `src/config_manager.py`

#### Class: `ConfigurationManager`

Manages loading, saving, and accessing system configuration parameters with JSON persistence. Provides dot-notation access to nested configuration values and automatic default config creation.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(config_path="config/ball_tracker_config.json")` | Initialize with path to configuration file. Does not load automatically. |
| `load` | `() → Dict[str,Any]` | Loads configuration from JSON file. If file is missing or corrupted, creates and saves a default configuration with sections: camera, detection, tracking, impact, calibration, grid, performance, and debug. Returns the loaded config dictionary. |
| `save` | `(config: Dict[str,Any])` | Saves configuration dictionary to JSON file with 2-space indentation. Creates config directory if needed. Updates internal `self.config`. |
| `get` | `(key: str, default=None) → Any` | Gets a configuration value using dot notation (e.g., `"camera.fps"`). Returns `default` if key not found. Supports nested keys. |
| `set` | `(key: str, value: Any)` | Sets a configuration value using dot notation. Creates intermediate dictionaries as needed for nested keys. |
| `_ensure_config_directory` | `()` | Internal method — creates the configuration directory if it doesn't exist. |

#### Attribute: `DEFAULT_CONFIG`

Class-level dictionary containing default configuration structure with sections:
- `camera`: index, resolution, fps
- `detection`: hsv_lower, hsv_upper, min_contour_area
- `tracking`: history_size, smoothing_window
- `impact`: velocity_threshold, confirmation_frames, position_tolerance, debounce_seconds
- `calibration`: homography_matrix, surface_width, surface_height
- `grid`: margin
- `performance`: max_latency_ms, cpu_warning_threshold
- `debug`: enabled, show_trajectory, show_grid, show_fps

---

### `src/models.py`

#### Type Aliases

| Name | Type | Description |
|------|------|-------------|
| `Position` | `Tuple[float, float]` | Represents an (x, y) coordinate pair |

#### Dataclasses

| Class | Fields | Description |
|-------|--------|-------------|
| `ImpactEvent` | `grid_index: int`, `timestamp: float`, `camera_position: Position`, `surface_position: Position` | Represents a ball impact event on the grid with both camera and surface coordinates |
| `DetectionResult` | `centroid: Optional[Position]`, `contour_area: float`, `processing_time_ms: float` | Result of ball detection in a single frame with performance metrics |
| `SystemState` | `is_running: bool`, `fps: float`, `frame_count: int`, `detection_rate: float`, `last_error: Optional[str]`, `impact_count: int` | Current state of the ball tracking system with runtime statistics |

#### Enums

| Enum | Values | Description |
|------|--------|-------------|
| `ImpactState` | `IDLE`, `MONITORING`, `DEBOUNCE` | State machine states for impact detection |
| `CameraState` | `UNINITIALIZED`, `RUNNING`, `ERROR`, `RECONNECTING` | State machine states for camera module |

---

### `config/config.py`

Central configuration file containing all tunable parameters as module-level constants. No classes or functions — just organized constant groups:

| Section | Key Constants | Description |
|---------|---------------|-------------|
| **Camera** | `CAMERA_ID=0`, `CAMERA_WIDTH=1280`, `CAMERA_HEIGHT=720`, `CAMERA_FPS=30` | Camera capture settings |
| **HSV Ranges** | `HSV_RANGES` dict | Color detection thresholds for red, green, blue, yellow |
| **Processing** | `GAUSSIAN_BLUR_KERNEL`, `MORPH_KERNEL_SIZE`, `MIN/MAX_CONTOUR_AREA` | Image processing parameters |
| **Tracking** | `TRAJECTORY_BUFFER_SIZE=32`, `SMOOTHING_WINDOW=5`, `MAX_DISTANCE=50` | Ball tracking parameters |
| **Impact** | `MOVING_VELOCITY_THRESHOLD=20.0`, `IMPACT_VELOCITY_DROP=0.3`, `DEBOUNCE_DURATION=0.5` | Impact detection thresholds |
| **Grid** | `GRID_ROWS=3`, `GRID_COLS=3`, `BOUNDARY_TOLERANCE_PCT=0.10` | Grid layout |
| **Game** | `QUESTIONS_PER_SESSION=10`, `POINTS_CORRECT=10`, `STREAK_BONUS=5` | Scoring and session settings |
| **Difficulty** | `DIFFICULTY` dict | Per-level grid size, timing, question count |
| **Audio** | `AUDIO_ENABLED`, `AUDIO_VOLUME=0.7`, sound file paths | Audio configuration |
| **UI** | `FONT_FAMILY`, font sizes, BGR colors | Visual settings |
| **Paths** | `QUESTION_BANK_PATH`, `CALIBRATION_DATA_PATH`, `SESSION_LOG_PATH` | File system paths |

---

## 7. Tools

### `tools/hsv_color_finder.py`

Interactive utility for finding optimal HSV color ranges for ball detection.

| Function | Signature | Description |
|----------|-----------|-------------|
| `nothing` | `(x)` | No-op callback required by OpenCV trackbars. |
| `run_hsv_finder` | `(camera_id=0)` | Opens three windows: "HSV Tuner" (filtered result with trackbars), "Original" (raw camera), and "Mask" (binary mask). User adjusts H/S/V min/max trackbars to isolate the ball color. Press `q` to quit (prints final values), `r` to reset. Outputs a config-ready HSV range string. |
| `main` | `()` | CLI entry point — parses `--camera` argument and runs `run_hsv_finder`. |

---

## 8. Main Entry Point

### `src/main.py`

Top-level entry point that routes CLI arguments to the appropriate game mode.

#### Class: `ColorDropdown`

Clickable dropdown UI component for selecting ball detection color in camera test mode. Renders on top of OpenCV frames with color swatches and expand/collapse behavior.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(colors, initial_color="red", x=0, y=10)` | Initialize with available colors and layout constants. |
| `_get_header_rect` | `(frame_w) → (x1,y1,x2,y2)` | Returns header bounding box (right-aligned). |
| `_get_item_rect` | `(frame_w, index) → (x1,y1,x2,y2)` | Returns bounding box for a dropdown item by index. |
| `handle_click` | `(mx, my, frame_w) → Optional[str]` | Handles mouse click — toggles dropdown or selects color. Returns color name if changed. |
| `draw` | `(frame) → np.ndarray` | Draws the dropdown on the frame with semi-transparent overlay: header shows selected color swatch + name + arrow. When expanded, shows all options with colored circles and selection checkmark. |

#### Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `parse_args` | `() → Namespace` | Parses CLI arguments: `--test-camera`, `--simulate`, `--pygame`, `--calibrate`, `--difficulty`, `--category`, `--color`, `--camera`, `--no-audio`, `--questions`. |
| `run_simulation` | `(args)` | Runs legacy OpenCV simulation mode — mouse clicks instead of camera. Renders game loop with question display, grid, feedback animations, and scoring. |
| `run_camera_game` | `(args)` | Runs the full camera-based game pipeline: camera capture → ball detection → tracking → impact detection → grid mapping → scoring → feedback overlay. Falls back to simulation if camera fails. |
| `test_camera` | `(args)` | Camera test mode with ball detection visualization. Shows FPS, tracking status, velocity, impact detection, and the **color dropdown picker** in the top-right corner. Supports both mouse clicks and keyboard `c` for color switching. |
| `run_calibration` | `(args)` | Launches the calibration wizard. Captures a reference frame, runs the interactive 4-point picker, then shows the calibration overlay for verification. |
| `run_pygame_game` | `(args)` | Launches the Pygame game window (default mode). |
| `main` | `()` | Entry point — parses args and routes to the appropriate mode. Default mode is `run_pygame_game`. |

---

*Documentation generated for Smart Learning System v1.0*

---

## 9. Modules Package

The `modules/` directory contains 6 additional learning modules (Modules 2–7). Each module is a self-contained package launched by the `Launcher` class. When complete, each module will expose a single entry-point function:

```python
def run(child_id: str) -> dict:
    """Run the module game loop.

    Args:
        child_id: UUID of the active child profile.

    Returns:
        Metrics dict with keys like 'score', 'accuracy', 'duration', etc.
        Returns empty dict if module is not yet implemented.
    """
```

---

### `modules/pose_matching/pose_comparator.py`

#### Class: `PoseComparator`

Extracts 33 body landmarks via MediaPipe Pose, normalizes them relative to the shoulder-hip bounding box, and computes cosine similarity against stored target poses to determine match accuracy.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(match_threshold=0.82, min_detection_confidence=0.5)` | Initialize MediaPipe Pose with given confidence. Loads target pose JSON files from `assets/poses/`. |
| `extract_landmarks` | `(frame: np.ndarray) → Optional[List[Tuple[float, float, float]]]` | Process a BGR frame through MediaPipe Pose. Returns 33 `(x, y, visibility)` tuples, or `None` if no pose detected. |
| `normalize_landmarks` | `(landmarks) → List[Tuple[float, float]]` | Normalizes raw landmarks to a consistent scale relative to the shoulder-hip bounding box. Returns `(x, y)` tuples for key joints only (shoulders, elbows, wrists, hips, knees, ankles — 12 landmarks). |
| `compare` | `(live_landmarks, target_name: str) → float` | Compares live landmarks against a named target pose using cosine similarity. Returns 0.0–1.0 score. Higher = better match. |
| `is_match` | `(similarity: float) → bool` | Returns `True` if similarity ≥ `match_threshold`. |
| `get_target_poses` | `() → List[str]` | Returns list of available target pose names loaded from `assets/poses/*.json`. |
| `get_target_pose` | `(name: str) → Optional[Dict]` | Returns a specific target pose dict by name, or `None`. |
| `get_skeleton_for_drawing` | `(landmarks, frame_w, frame_h) → Tuple[List, List]` | Converts landmarks to pixel coordinates. Returns `(points, connections)` for drawing skeleton overlay. |
| `release` | `()` | Release MediaPipe resources. |

#### Constants

| Name | Value | Description |
|------|-------|-------------|
| `KEY_LANDMARKS` | `[11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]` | Landmark indices used for comparison (shoulders, elbows, wrists, hips, knees, ankles). |
| `SKELETON_CONNECTIONS` | 11 connection pairs | Joint pairs for drawing skeleton lines (arms, torso, legs). |
| `ASSETS_DIR` | `assets/poses/` | Directory for target pose JSON files. |

#### Target Pose JSON Format

```json
{
    "name": "tree_pose",
    "keypoints": [
        {"x": 0.12, "y": -0.45},
        {"x": -0.11, "y": -0.44}
    ]
}
```

---

### Planned Module Entry Points (🔜 Coming Soon)

| Module | Entry File | Function | Status |
|--------|-----------|----------|--------|
| Pose Matching | `modules/pose_matching/pose_game.py` | `run(child_id) → dict` | 🔧 In Progress |
| Empathy Training | `modules/empathy_training/empathy_game.py` | `run(child_id) → dict` | 🔜 Week 3 |
| Memory Game | `modules/memory_game/memory_game.py` | `run(child_id) → dict` | 🔜 Week 4 |
| Reading | `modules/reading/reading_game.py` | `run(child_id) → dict` | 🔜 Week 4 |
| Grab & Sort | `modules/grab_sort/grab_sort_game.py` | `run(child_id) → dict` | 🔜 Week 5 |
| Who's That? | `modules/whos_that/whos_that_game.py` | `run(child_id) → dict` | 🔜 Week 6 |

---

## 10. Launcher

### `main.py` (Project Root)

The top-level launcher application. Manages child profile selection, module routing, and session logging.

#### Class: `Theme`

Unified design tokens for the launcher UI. No methods — constants only.

| Section | Key Constants | Description |
|---------|---------------|-------------|
| **Window** | `WIDTH=1280`, `HEIGHT=800`, `FPS=60` | Display settings |
| **Palette** | `PRIMARY`, `SECONDARY`, `SUCCESS`, `DANGER`, `PURPLE` | Accent colours |
| **Text** | `TEXT_PRIMARY`, `TEXT_SECONDARY`, `TEXT_MUTED` | Typography colours |
| **Cards** | `CARD_BG`, `CARD_HOVER`, `CARD_BORDER`, `CARD_RADIUS=16` | Card styling |
| **Inputs** | `INPUT_BG`, `INPUT_BORDER`, `INPUT_ACTIVE`, `INPUT_TEXT` | Form field styling |
| **Modules** | `MODULE_COLOURS`, `MODULE_ICONS`, `MODULE_LABELS`, `MODULE_DESCRIPTIONS` | Per-module colours, emoji icons, display names, and short descriptions |
| **Fonts** | `FONT_TITLE=52` … `FONT_HUGE=72` | 7 font size tiers |
| **Animation** | `HOVER_GROW=4`, `TRANSITION_SPEED=8.0`, `PARTICLE_COUNT=30` | UI animation parameters |

#### Class: `Launcher`

Pygame-based launcher with three screens: Child Selection, Add Child, and Module Selection.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `()` | Initializes Pygame, fonts, `ChildProfileManager`, `SessionLogger`, particles, and state. |
| `run` | `()` | Main loop: 60 FPS event → update → draw cycle. |
| `_handle_event` | `(event)` | Routes Pygame events to the current state handler. |
| `_draw` | `()` | Draws gradient background, particles, and state-specific UI. |
| `_draw_child_select` | `()` | Renders child profile cards with avatar circles, names, ages, and session counts. |
| `_draw_child_card` | `(index, child, total)` | Draws a single child card with avatar initials, hover glow, and stats. |
| `_draw_add_child` | `()` | Renders the "New Learner" form with name/age inputs, colour picker, and submit button. |
| `_submit_add_child` | `()` | Validates form (name required, age 2–10) and creates a new child profile. |
| `_draw_module_select` | `()` | Renders the 7 module cards in a 4+3 grid layout with greeting, XP display, and back button. |
| `_draw_module_card` | `(index, module_name)` | Draws a single module card with icon, label, description, colour accent, and hover effects. |
| `_launch_module` | `(module_name)` | Imports and runs the selected module. Logs session on return with duration and metrics. |
| `_launch_ball_tracking` | `()` | Launches `src/main.py --pygame` as a subprocess. |
| `_show_coming_soon` | `(module_name)` | Shows a 1.5-second animated overlay for unimplemented modules. |

#### Helper Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `hex_to_rgb` | `(hex_color: str) → Tuple[int,int,int]` | Converts hex colour string (e.g., `"#FF6B64"`) to RGB tuple. |
| `lerp_color` | `(c1, c2, t: float) → Tuple` | Linearly interpolates between two RGB colours. `t` clamped to 0.0–1.0. |
| `draw_rounded_rect` | `(surface, rect, color, radius, border=0, border_color=None)` | Draws a rounded rectangle with optional border on a Pygame surface. |
| `draw_gradient_bg` | `(surface, top_color, bot_color, mid_color=None)` | Draws a vertical gradient background with optional midpoint colour. |

#### Class: `Particle`

Floating decorative particle for background ambiance.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `()` | Randomizes position, size, speed, alpha, and wobble parameters. |
| `update` | `(dt: float)` | Moves particle upward with sine-wave wobble. Wraps around screen edges. |
| `draw` | `(surface)` | Draws a soft translucent circle with pulsing alpha. |

---

*Documentation generated for Smart Learning System v2.0 — 7 Modules*
