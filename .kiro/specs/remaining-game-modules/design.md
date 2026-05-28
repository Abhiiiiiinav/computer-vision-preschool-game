# Design Document: Remaining Game Modules

## Overview

This design covers the implementation of three remaining educational game modules for the Smart Learning System: Grab & Sort (classification/STEM), Who's That? (deduction/attention), and Pose Matching (gross motor). Each module follows the established architecture pattern with a `run(child_id: str) -> dict` entry point, Pygame UI (1024×768), programmatic content generation, and metrics-based feedback. The modules integrate with the existing launcher system and share common UI themes while targeting distinct developmental domains for kindergarten children (ages 4-6).

## Architecture

The three modules share a unified architecture that integrates with the existing Smart Learning System launcher:

```mermaid
graph TD
    A[Launcher main.py] --> B[Module Selection]
    B --> C[Grab & Sort]
    B --> D[Who's That?]
    B --> E[Pose Matching]
    
    C --> C1[grab_sort_game.py]
    D --> D1[whos_that_game.py]
    E --> E1[pose_game.py]
    
    C1 --> F[Pygame UI 1024x768]
    D1 --> F
    E1 --> F
    
    C1 --> G[Metrics Dict]
    D1 --> G
    E1 --> G
    
    E1 --> H[PoseComparator]
    H --> I[MediaPipe Pose]
    H --> J[Camera Feed]
```

### Sequence Diagram: Module Execution Flow

```mermaid
sequenceDiagram
    participant L as Launcher
    participant M as Module Game
    participant P as Pygame
    participant C as Camera/PoseComparator
    participant S as SessionLogger
    
    L->>M: run(child_id)
    M->>P: Initialize window (1024x768)
    M->>M: Load game content
    
    alt Pose Matching Module
        M->>C: Initialize camera & PoseComparator
        C-->>M: Camera ready / fallback mode
    end
    
    loop Game Loop
        P->>M: Handle events (mouse, keyboard)
        M->>M: Update game state
        alt Pose Matching
            M->>C: Extract landmarks & compare
            C-->>M: Similarity score
        end
        M->>P: Render frame
    end
    
    M->>M: Calculate metrics
    M->>S: Log session data
    M-->>L: Return metrics dict
    L->>L: Display summary
```

## Components and Interfaces

### Module 1: Grab & Sort Game

**Purpose**: Drag-and-drop classification game where children sort objects into category bins, developing fine motor skills and classification reasoning.

**Interface**:
```python
def run(child_id: str) -> dict:
    """Entry point for Grab & Sort module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    pass

class GrabSortGame:
    """Main game controller for drag-and-drop sorting."""
    
    def __init__(self, child_id: str):
        """Initialize game with child profile."""
        pass
    
    def run(self) -> dict:
        """Execute game loop and return metrics."""
        pass

class SortableObject:
    """Represents a draggable object with category."""
    
    def __init__(self, name: str, category: str, color: tuple, position: tuple):
        """Create sortable object with visual properties."""
        pass
    
    def update_position(self, pos: tuple) -> None:
        """Update object position during drag."""
        pass
    
    def check_collision(self, bin_rect: pygame.Rect) -> bool:
        """Check if object overlaps with a bin."""
        pass

class CategoryBin:
    """Represents a target bin for sorting."""
    
    def __init__(self, category: str, rect: pygame.Rect, color: tuple):
        """Create category bin with visual bounds."""
        pass
    
    def accepts(self, obj: SortableObject) -> bool:
        """Check if object belongs in this bin."""
        pass
    
    def animate_feedback(self, correct: bool) -> None:
        """Show visual feedback (green flash / red shake)."""
        pass
```

**Responsibilities**:
- Generate 10 rounds with 3 objects per round
- Manage drag-and-drop interaction (mouse click, drag, release)
- Validate object-to-bin matching
- Provide immediate visual feedback (green flash for correct, red shake for incorrect)
- Track metrics: objects_sorted, correct, wrong_bins, accuracy, avg_time
- Rotate through categories: colors, animals/plants, shapes, food groups

### Module 2: Who's That? Game

**Purpose**: Progressive clue-based deduction game where children identify mystery objects using minimal clues, developing attention and logical reasoning.

**Interface**:
```python
def run(child_id: str) -> dict:
    """Entry point for Who's That? module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    pass

class WhosThatGame:
    """Main game controller for clue-based deduction."""
    
    def __init__(self, child_id: str):
        """Initialize game with child profile."""
        pass
    
    def run(self) -> dict:
        """Execute game loop and return metrics."""
        pass

class Riddle:
    """Represents a mystery object with progressive clues."""
    
    def __init__(self, answer: str, clues: dict, options: list):
        """Create riddle with clues and answer options.
        
        Args:
            answer: Correct answer string
            clues: Dict with keys 'habitat', 'sound', 'feature'
            options: List of 4 answer option strings
        """
        pass
    
    def reveal_clue(self, clue_type: str) -> str:
        """Reveal a specific clue and return its text."""
        pass
    
    def calculate_stars(self, clues_used: int) -> int:
        """Calculate star rating based on clues used (1-3 stars)."""
        pass

class AnswerCard:
    """Represents a clickable answer option."""
    
    def __init__(self, text: str, rect: pygame.Rect, emoji: str):
        """Create answer card with visual representation."""
        pass
    
    def draw(self, surface: pygame.Surface, fonts: dict) -> None:
        """Render card with emoji and label."""
        pass
```

**Responsibilities**:
- Display mystery object as dark silhouette initially
- Provide 3 clue buttons (habitat, sound, feature) for progressive reveal
- Show 4 answer options as emoji-labeled cards
- Calculate star rating: 3★ (1 clue), 2★ (2 clues), 1★ (3 clues)
- Track metrics: riddles_solved, avg_clues_used, accuracy, total_stars
- Manage 20 built-in riddles (animals, fruits, community helpers)

### Module 3: Pose Matching Game

**Purpose**: Camera-based pose mirroring game where children match target poses using real-time body tracking, developing gross motor skills and body awareness.

**Interface**:
```python
def run(child_id: str) -> dict:
    """Entry point for Pose Matching module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    pass

class PoseGame:
    """Main game controller for pose matching."""
    
    def __init__(self, child_id: str):
        """Initialize game with child profile and camera."""
        pass
    
    def run(self) -> dict:
        """Execute game loop and return metrics."""
        pass
    
    def _init_camera(self) -> bool:
        """Initialize camera and PoseComparator, return success status."""
        pass
    
    def _fallback_quiz_mode(self) -> dict:
        """Run pose quiz mode if camera unavailable."""
        pass

class PoseRound:
    """Represents a single pose matching challenge."""
    
    def __init__(self, pose_name: str, target_data: dict):
        """Create pose round with target pose data.
        
        Args:
            pose_name: Name of the pose (e.g., "Star Jump", "Tree Pose")
            target_data: Target pose landmark data from PoseComparator
        """
        pass
    
    def update_similarity(self, live_landmarks: list) -> float:
        """Compare live pose to target and return similarity score."""
        pass
    
    def is_success(self, similarity: float) -> bool:
        """Check if similarity meets threshold (≥82%)."""
        pass

class SimilarityMeter:
    """Visual meter showing real-time pose similarity."""
    
    def __init__(self, rect: pygame.Rect):
        """Create similarity meter with position."""
        pass
    
    def update(self, similarity: float) -> None:
        """Update meter fill level (0.0 to 1.0)."""
        pass
    
    def draw(self, surface: pygame.Surface) -> None:
        """Render meter with color gradient (red → yellow → green)."""
        pass
```

**Responsibilities**:
- Initialize camera and MediaPipe Pose via existing PoseComparator
- Display split layout: left = target pose description/diagram, right = live camera feed
- Extract landmarks and compute cosine similarity in real-time
- Show similarity meter that fills as child matches pose
- Require ≥82% similarity for success
- Manage 8 built-in poses as embedded data
- Track metrics: poses_attempted, poses_matched, avg_similarity, best_similarity
- Fallback to pose quiz mode if camera unavailable

## Data Models

### Grab & Sort Data Model

```python
class SortingRound:
    """Data model for a single sorting round."""
    round_number: int
    category: str  # "colors", "animals", "shapes", "food_groups"
    objects: List[SortableObject]
    bins: List[CategoryBin]
    start_time: float
    correct_count: int
    wrong_attempts: int
```

**Validation Rules**:
- Each round must have exactly 3 objects
- Each round must have 2-3 category bins
- Object categories must match at least one bin category
- Round duration tracked from first object drag to last correct placement

### Who's That? Data Model

```python
class RiddleData:
    """Data model for a riddle challenge."""
    riddle_id: str
    answer: str
    clues: Dict[str, str]  # {"habitat": "...", "sound": "...", "feature": "..."}
    options: List[str]  # 4 answer options including correct answer
    clues_revealed: List[str]  # Track which clues have been shown
    start_time: float
    stars_earned: int  # 1-3 based on clues used
```

**Validation Rules**:
- Clues dict must contain exactly 3 keys: habitat, sound, feature
- Options list must contain exactly 4 items
- Correct answer must be present in options list
- Stars calculated as: 1 clue used = 3★, 2 clues = 2★, 3 clues = 1★

### Pose Matching Data Model

```python
class PoseAttempt:
    """Data model for a pose matching attempt."""
    pose_name: str
    target_landmarks: List[Tuple[float, float]]  # Normalized keypoints
    max_similarity: float  # Best similarity achieved during attempt
    success: bool  # True if similarity ≥ 0.82
    duration: float  # Time spent attempting pose
    frame_count: int  # Number of frames processed
```

**Validation Rules**:
- Target landmarks must contain exactly 12 keypoints (KEY_LANDMARKS from PoseComparator)
- Similarity must be in range [0.0, 1.0]
- Success threshold is 0.82 (82%)
- Duration must be positive
- Fallback quiz mode uses different data structure (image-based selection)

## Algorithmic Pseudocode

### Grab & Sort: Main Game Loop

```python
def run_grab_sort_game(child_id: str) -> dict:
    """
    Main game loop for Grab & Sort module.
    
    Preconditions:
        - child_id is non-empty string
        - Pygame is initialized
        - Display surface is available (1024x768)
    
    Postconditions:
        - Returns valid metrics dict with required keys
        - All Pygame resources are cleaned up
        - Game state is properly finalized
    
    Loop Invariants:
        - round_number ≤ 10 (max rounds)
        - 0 ≤ correct_count ≤ objects_sorted
        - All active objects have valid positions
    """
    # Initialize game state
    game = GrabSortGame(child_id)
    pygame.init()
    screen = pygame.display.set_mode((1024, 768))
    clock = pygame.time.Clock()
    
    round_number = 0
    objects_sorted = 0
    correct_count = 0
    wrong_bins = 0
    running = True
    
    # Main game loop
    while running and round_number < 10:
        # INVARIANT: round_number ≤ 10
        assert round_number <= 10
        
        # Setup new round
        round_number += 1
        current_round = game.setup_round(round_number)
        objects_remaining = 3
        
        # Round loop
        while objects_remaining > 0 and running:
            # INVARIANT: 0 ≤ objects_remaining ≤ 3
            assert 0 <= objects_remaining <= 3
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    game.start_drag(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    result = game.end_drag(event.pos)
                    if result.placed:
                        objects_sorted += 1
                        if result.correct:
                            correct_count += 1
                            objects_remaining -= 1
                        else:
                            wrong_bins += 1
                elif event.type == pygame.MOUSEMOTION:
                    game.update_drag(event.pos)
            
            # Update and render
            game.update(clock.get_time() / 1000.0)
            game.draw(screen)
            pygame.display.flip()
            clock.tick(60)
        
        # INVARIANT: All objects placed correctly
        assert objects_remaining == 0 or not running
    
    # Calculate final metrics
    accuracy = (correct_count / objects_sorted * 100) if objects_sorted > 0 else 0
    
    # POSTCONDITION: Valid metrics dict
    metrics = {
        "objects_sorted": objects_sorted,
        "correct": correct_count,
        "wrong_bins": wrong_bins,
        "accuracy": accuracy,
        "rounds_completed": round_number
    }
    
    pygame.quit()
    return metrics
```


### Who's That?: Riddle Resolution Algorithm

```python
def solve_riddle(riddle: RiddleData, selected_option: str) -> dict:
    """
    Process riddle answer and calculate score.
    
    Preconditions:
        - riddle is valid RiddleData instance
        - riddle.clues_revealed is non-empty (at least 1 clue shown)
        - selected_option is in riddle.options
    
    Postconditions:
        - Returns dict with is_correct, stars_earned, clues_used
        - stars_earned in range [1, 3]
        - If correct: stars_earned = 4 - len(clues_revealed)
        - If incorrect: stars_earned = 0
    """
    clues_used = len(riddle.clues_revealed)
    
    # PRECONDITION: At least one clue revealed
    assert clues_used >= 1, "Must reveal at least one clue"
    assert clues_used <= 3, "Maximum 3 clues available"
    
    is_correct = (selected_option == riddle.answer)
    
    if is_correct:
        # Calculate stars: fewer clues = more stars
        # 1 clue = 3★, 2 clues = 2★, 3 clues = 1★
        stars_earned = 4 - clues_used
        
        # POSTCONDITION: Stars in valid range
        assert 1 <= stars_earned <= 3
    else:
        stars_earned = 0
    
    result = {
        "is_correct": is_correct,
        "stars_earned": stars_earned,
        "clues_used": clues_used,
        "answer": riddle.answer
    }
    
    return result


def run_whos_that_game(child_id: str) -> dict:
    """
    Main game loop for Who's That? module.
    
    Preconditions:
        - child_id is non-empty string
        - 20 riddles loaded and available
        - Pygame initialized
    
    Postconditions:
        - Returns metrics dict with riddles_solved, avg_clues_used, accuracy, total_stars
        - All riddles attempted or game quit
        - Resources cleaned up
    
    Loop Invariants:
        - 0 ≤ riddles_solved ≤ riddles_attempted
        - 1 ≤ clues_revealed ≤ 3 for current riddle
        - total_stars ≥ 0
    """
    game = WhosThatGame(child_id)
    riddles = game.load_riddles()  # 20 built-in riddles
    
    riddles_attempted = 0
    riddles_solved = 0
    total_clues_used = 0
    total_stars = 0
    running = True
    
    while riddles_attempted < len(riddles) and running:
        current_riddle = riddles[riddles_attempted]
        riddles_attempted += 1
        
        # Show silhouette and clue buttons
        game.show_mystery_silhouette()
        clues_revealed = []
        answer_selected = False
        
        # Riddle interaction loop
        while not answer_selected and running:
            # INVARIANT: 0 ≤ len(clues_revealed) ≤ 3
            assert len(clues_revealed) <= 3
            
            event = game.get_event()
            
            if event.type == "clue_button_click":
                if event.clue_type not in clues_revealed:
                    clue_text = current_riddle.reveal_clue(event.clue_type)
                    clues_revealed.append(event.clue_type)
                    game.display_clue(clue_text)
            
            elif event.type == "answer_card_click":
                if len(clues_revealed) > 0:
                    result = solve_riddle(current_riddle, event.selected_option)
                    
                    if result["is_correct"]:
                        riddles_solved += 1
                        total_stars += result["stars_earned"]
                    
                    total_clues_used += result["clues_used"]
                    game.show_feedback(result)
                    answer_selected = True
            
            elif event.type == "quit":
                running = False
            
            game.render()
        
        # INVARIANT: Riddle completed or quit
        assert answer_selected or not running
    
    # Calculate metrics
    avg_clues = total_clues_used / riddles_attempted if riddles_attempted > 0 else 0
    accuracy = (riddles_solved / riddles_attempted * 100) if riddles_attempted > 0 else 0
    
    metrics = {
        "riddles_solved": riddles_solved,
        "riddles_attempted": riddles_attempted,
        "avg_clues_used": round(avg_clues, 2),
        "accuracy": round(accuracy, 1),
        "total_stars": total_stars
    }
    
    return metrics
```


### Pose Matching: Similarity Calculation Algorithm

```python
def calculate_pose_similarity(live_landmarks: list, target_landmarks: list) -> float:
    """
    Calculate cosine similarity between live and target pose.
    
    Preconditions:
        - live_landmarks contains 33 MediaPipe landmarks (x, y, visibility)
        - target_landmarks contains 12 normalized keypoints (x, y)
        - All landmark coordinates are in range [0.0, 1.0]
    
    Postconditions:
        - Returns similarity score in range [0.0, 1.0]
        - Higher score indicates better match
        - Score ≥ 0.82 indicates successful pose match
    """
    # Extract key landmarks (shoulders, elbows, wrists, hips, knees, ankles)
    KEY_INDICES = [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]
    
    # PRECONDITION: Valid landmark data
    assert len(live_landmarks) == 33, "Must have 33 MediaPipe landmarks"
    assert len(target_landmarks) == 12, "Must have 12 target keypoints"
    
    # Normalize live landmarks
    live_keypoints = normalize_landmarks(live_landmarks, KEY_INDICES)
    
    # INVARIANT: Same number of keypoints for comparison
    assert len(live_keypoints) == len(target_landmarks)
    
    # Flatten to vectors
    live_vector = []
    target_vector = []
    
    for i in range(len(live_keypoints)):
        live_vector.extend([live_keypoints[i][0], live_keypoints[i][1]])
        target_vector.extend([target_landmarks[i][0], target_landmarks[i][1]])
    
    # Compute cosine similarity
    dot_product = sum(a * b for a, b in zip(live_vector, target_vector))
    live_magnitude = math.sqrt(sum(x * x for x in live_vector))
    target_magnitude = math.sqrt(sum(x * x for x in target_vector))
    
    if live_magnitude < 1e-8 or target_magnitude < 1e-8:
        return 0.0
    
    similarity = dot_product / (live_magnitude * target_magnitude)
    
    # POSTCONDITION: Similarity in valid range
    similarity = max(0.0, min(1.0, similarity))
    assert 0.0 <= similarity <= 1.0
    
    return similarity


def normalize_landmarks(landmarks: list, key_indices: list) -> list:
    """
    Normalize landmarks relative to body size.
    
    Preconditions:
        - landmarks contains 33 valid landmarks
        - key_indices contains valid landmark indices
        - Shoulder and hip landmarks are visible
    
    Postconditions:
        - Returns normalized (x, y) coordinates for key landmarks
        - Coordinates are scale-invariant (relative to shoulder width)
        - Center point is mid-torso
    """
    # Reference points: shoulders (11, 12) and hips (23, 24)
    l_shoulder = landmarks[11]
    r_shoulder = landmarks[12]
    l_hip = landmarks[23]
    r_hip = landmarks[24]
    
    # Calculate center point (mid-torso)
    cx = (l_shoulder[0] + r_shoulder[0] + l_hip[0] + r_hip[0]) / 4
    cy = (l_shoulder[1] + r_shoulder[1] + l_hip[1] + r_hip[1]) / 4
    
    # Calculate scale factor (shoulder width)
    shoulder_width = math.sqrt(
        (r_shoulder[0] - l_shoulder[0]) ** 2 +
        (r_shoulder[1] - l_shoulder[1]) ** 2
    )
    
    # Prevent division by zero
    if shoulder_width < 0.01:
        shoulder_width = 0.01
    
    # Normalize key landmarks
    normalized = []
    for idx in key_indices:
        lm = landmarks[idx]
        nx = (lm[0] - cx) / shoulder_width
        ny = (lm[1] - cy) / shoulder_width
        normalized.append((nx, ny))
    
    # POSTCONDITION: Correct number of normalized points
    assert len(normalized) == len(key_indices)
    
    return normalized
```


def run_pose_matching_game(child_id: str) -> dict:
    """
    Main game loop for Pose Matching module.
    
    Preconditions:
        - child_id is non-empty string
        - Camera available OR fallback mode enabled
        - MediaPipe Pose initialized OR quiz mode available
        - 8 target poses loaded
    
    Postconditions:
        - Returns metrics dict with poses_attempted, poses_matched, avg_similarity, best_similarity
        - Camera resources released
        - Pygame cleaned up
    
    Loop Invariants:
        - 0 ≤ poses_matched ≤ poses_attempted
        - 0.0 ≤ current_similarity ≤ 1.0
        - best_similarity ≥ avg_similarity
    """
    game = PoseGame(child_id)
    
    # Initialize camera and pose comparator
    camera_available = game.init_camera()
    
    if not camera_available:
        # Fallback to quiz mode
        return game.run_quiz_mode()
    
    # Load 8 target poses
    target_poses = game.load_target_poses()
    
    poses_attempted = 0
    poses_matched = 0
    total_similarity = 0.0
    best_similarity = 0.0
    running = True
    
    MATCH_THRESHOLD = 0.82
    
    while poses_attempted < len(target_poses) and running:
        current_pose = target_poses[poses_attempted]
        poses_attempted += 1
        
        # Show target pose description and diagram
        game.display_target_pose(current_pose)
        
        max_similarity_this_round = 0.0
        pose_matched = False
        start_time = time.time()
        
        # Pose matching loop
        while not pose_matched and running:
            # Capture frame
            frame = game.capture_frame()
            if frame is None:
                break
            
            # Extract landmarks
            live_landmarks = game.pose_comparator.extract_landmarks(frame)
            
            if live_landmarks is not None:
                # Calculate similarity
                similarity = calculate_pose_similarity(
                    live_landmarks,
                    current_pose.target_landmarks
                )
                
                # INVARIANT: Similarity in valid range
                assert 0.0 <= similarity <= 1.0
                
                # Update max similarity
                max_similarity_this_round = max(max_similarity_this_round, similarity)
                
                # Update similarity meter
                game.update_similarity_meter(similarity)
                
                # Check for match
                if similarity >= MATCH_THRESHOLD:
                    pose_matched = True
                    poses_matched += 1
                    game.show_success_feedback()
            
            # Render frame with overlay
            game.render_frame(frame, live_landmarks)
            
            # Handle events
            if game.check_quit_event():
                running = False
            
            # Timeout after 30 seconds
            if time.time() - start_time > 30:
                break
        
        # Update statistics
        total_similarity += max_similarity_this_round
        best_similarity = max(best_similarity, max_similarity_this_round)
        
        # INVARIANT: best_similarity is maximum seen
        assert best_similarity >= max_similarity_this_round
    
    # Calculate final metrics
    avg_similarity = (total_similarity / poses_attempted) if poses_attempted > 0 else 0.0
    
    # POSTCONDITION: avg_similarity ≤ best_similarity
    assert avg_similarity <= best_similarity or poses_attempted == 0
    
    metrics = {
        "poses_attempted": poses_attempted,
        "poses_matched": poses_matched,
        "avg_similarity": round(avg_similarity * 100, 1),  # Convert to percentage
        "best_similarity": round(best_similarity * 100, 1),
        "accuracy": round((poses_matched / poses_attempted * 100), 1) if poses_attempted > 0 else 0
    }
    
    # Release resources
    game.release_camera()
    pygame.quit()
    
    return metrics
```

## Key Functions with Formal Specifications

### Function 1: setup_round() - Grab & Sort

```python
def setup_round(round_number: int, category: str) -> SortingRound:
    """
    Create a new sorting round with objects and bins.
    
    Preconditions:
        - 1 ≤ round_number ≤ 10
        - category in ["colors", "animals", "shapes", "food_groups"]
    
    Postconditions:
        - Returns SortingRound with exactly 3 objects
        - Returns SortingRound with 2-3 bins
        - Each object's category matches at least one bin
        - Object positions are randomized at top of screen
        - Bin positions are fixed at bottom of screen
    
    Loop Invariants:
        - N/A (no loops in this function)
    """
    pass
```

### Function 2: reveal_clue() - Who's That?

```python
def reveal_clue(riddle: RiddleData, clue_type: str) -> str:
    """
    Reveal a specific clue for the riddle.
    
    Preconditions:
        - riddle is valid RiddleData instance
        - clue_type in ["habitat", "sound", "feature"]
        - clue_type not already in riddle.clues_revealed
    
    Postconditions:
        - Returns non-empty clue text string
        - clue_type added to riddle.clues_revealed
        - len(riddle.clues_revealed) ≤ 3
        - Clue text matches riddle.clues[clue_type]
    
    Loop Invariants:
        - N/A (no loops in this function)
    """
    pass
```

### Function 3: extract_and_compare_pose() - Pose Matching

```python
def extract_and_compare_pose(
    frame: np.ndarray,
    target_landmarks: list,
    pose_comparator: PoseComparator
) -> float:
    """
    Extract landmarks from frame and compare to target pose.
    
    Preconditions:
        - frame is valid BGR image (H, W, 3)
        - target_landmarks contains 12 normalized keypoints
        - pose_comparator is initialized and ready
    
    Postconditions:
        - Returns similarity score in range [0.0, 1.0]
        - Returns 0.0 if no pose detected in frame
        - Does not modify input frame or target_landmarks
    
    Loop Invariants:
        - N/A (no loops in this function)
    """
    pass
```

## Example Usage

### Grab & Sort Module

```python
# Example 1: Run module from launcher
from modules.grab_sort.grab_sort_game import run

metrics = run(child_id="child_001")
print(f"Objects sorted: {metrics['objects_sorted']}")
print(f"Accuracy: {metrics['accuracy']}%")

# Example 2: Create custom sorting round
game = GrabSortGame("child_001")
round_data = game.setup_round(round_number=1, category="colors")

# Round contains 3 objects and 2-3 bins
assert len(round_data.objects) == 3
assert 2 <= len(round_data.bins) <= 3

# Example 3: Handle drag-and-drop
for event in pygame.event.get():
    if event.type == pygame.MOUSEBUTTONDOWN:
        game.start_drag(event.pos)
    elif event.type == pygame.MOUSEBUTTONUP:
        result = game.end_drag(event.pos)
        if result.correct:
            print("Correct placement!")
```


### Who's That? Module

```python
# Example 1: Run module from launcher
from modules.whos_that.whos_that_game import run

metrics = run(child_id="child_001")
print(f"Riddles solved: {metrics['riddles_solved']}")
print(f"Average clues used: {metrics['avg_clues_used']}")
print(f"Total stars: {metrics['total_stars']}")

# Example 2: Create and solve riddle
riddle = Riddle(
    answer="elephant",
    clues={
        "habitat": "Lives in Africa and Asia",
        "sound": "Makes a loud trumpet sound",
        "feature": "Has a long trunk and big ears"
    },
    options=["elephant", "giraffe", "lion", "zebra"]
)

# Reveal clues progressively
clue1 = riddle.reveal_clue("habitat")
print(clue1)  # "Lives in Africa and Asia"

# Calculate stars based on clues used
stars = riddle.calculate_stars(clues_used=1)
print(f"Stars earned: {stars}")  # 3 stars for using only 1 clue

# Example 3: Complete riddle workflow
game = WhosThatGame("child_001")
game.show_mystery_silhouette()

# Child clicks clue buttons
game.on_clue_button_click("habitat")
game.on_clue_button_click("sound")

# Child selects answer
result = game.on_answer_selected("elephant")
print(f"Correct: {result['is_correct']}, Stars: {result['stars_earned']}")
```

### Pose Matching Module

```python
# Example 1: Run module from launcher
from modules.pose_matching.pose_game import run

metrics = run(child_id="child_001")
print(f"Poses matched: {metrics['poses_matched']}/{metrics['poses_attempted']}")
print(f"Average similarity: {metrics['avg_similarity']}%")
print(f"Best similarity: {metrics['best_similarity']}%")

# Example 2: Initialize with camera
game = PoseGame("child_001")
camera_ready = game.init_camera()

if camera_ready:
    # Run pose matching mode
    metrics = game.run()
else:
    # Fallback to quiz mode
    metrics = game.run_quiz_mode()

# Example 3: Real-time pose comparison
pose_comparator = PoseComparator(match_threshold=0.82)
target_pose = pose_comparator.get_target_pose("Star Jump")

while True:
    frame = camera.read()
    live_landmarks = pose_comparator.extract_landmarks(frame)
    
    if live_landmarks:
        similarity = pose_comparator.compare(live_landmarks, "Star Jump")
        print(f"Similarity: {similarity * 100:.1f}%")
        
        if pose_comparator.is_match(similarity):
            print("Pose matched!")
            break

# Example 4: Fallback quiz mode
# If camera unavailable, show pose images and ask child to select
quiz_metrics = game.run_quiz_mode()
# Quiz mode shows 4 pose images, child clicks the one matching the description
```

## Correctness Properties

### Universal Quantification Statements

**Grab & Sort Module:**

1. **P1: Valid Round Structure**
   - ∀ round ∈ SortingRounds: len(round.objects) = 3 ∧ 2 ≤ len(round.bins) ≤ 3

2. **P2: Object-Bin Matching**
   - ∀ obj ∈ round.objects: ∃ bin ∈ round.bins: bin.category = obj.category

3. **P3: Accuracy Calculation**
   - ∀ game_session: accuracy = (correct_count / objects_sorted × 100) ∧ 0 ≤ accuracy ≤ 100

4. **P4: Drag State Consistency**
   - ∀ t ∈ game_time: (dragging = True) ⟹ (dragged_object ≠ None)

5. **P5: Round Completion**
   - ∀ round: round.complete ⟺ (∀ obj ∈ round.objects: obj.correctly_placed = True)

**Who's That? Module:**

1. **P6: Clue Progression**
   - ∀ riddle ∈ Riddles: 0 ≤ len(riddle.clues_revealed) ≤ 3

2. **P7: Star Rating Calculation**
   - ∀ riddle: (clues_used = 1 ⟹ stars = 3) ∧ (clues_used = 2 ⟹ stars = 2) ∧ (clues_used = 3 ⟹ stars = 1)

3. **P8: Answer Validation**
   - ∀ riddle: riddle.answer ∈ riddle.options ∧ len(riddle.options) = 4

4. **P9: Clue Uniqueness**
   - ∀ riddle, clue_type: clue_type can only be revealed once per riddle

5. **P10: Average Clues Calculation**
   - ∀ game_session: avg_clues = Σ(clues_used) / riddles_attempted ∧ 1 ≤ avg_clues ≤ 3

**Pose Matching Module:**

1. **P11: Similarity Range**
   - ∀ comparison: 0.0 ≤ similarity ≤ 1.0

2. **P12: Match Threshold**
   - ∀ pose_attempt: matched ⟺ (similarity ≥ 0.82)

3. **P13: Landmark Count**
   - ∀ live_pose: len(extract_landmarks(frame)) = 33 ∨ extract_landmarks(frame) = None

4. **P14: Normalized Keypoints**
   - ∀ normalized_pose: len(keypoints) = 12 ∧ (∀ kp ∈ keypoints: kp is scale-invariant)

5. **P15: Best Similarity Monotonicity**
   - ∀ t1, t2 ∈ game_time where t1 < t2: best_similarity(t2) ≥ best_similarity(t1)

## Error Handling

### Error Scenario 1: Camera Initialization Failure (Pose Matching)

**Condition**: Camera not available, MediaPipe not installed, or camera permissions denied

**Response**: 
- Log warning message: "Camera unavailable, switching to quiz mode"
- Initialize fallback quiz mode with pose image selection
- Display message to user: "Camera not detected. Playing in quiz mode!"

**Recovery**:
- Quiz mode shows 4 pose images per round
- Child clicks image matching the pose description
- Metrics track quiz_mode_accuracy instead of similarity scores
- Game continues normally with alternative interaction method

### Error Scenario 2: Invalid Drag Operation (Grab & Sort)

**Condition**: Mouse released outside any bin, or object dragged out of bounds

**Response**:
- Return object to original position with smooth animation
- Play "whoosh" sound effect
- No penalty applied to score
- Object remains available for re-dragging

**Recovery**:
- Reset object position to spawn point
- Clear drag state (dragging = False, dragged_object = None)
- Continue game loop normally

### Error Scenario 3: No Clues Revealed (Who's That?)

**Condition**: Child attempts to select answer before revealing any clues

**Response**:
- Disable answer card clicks until at least one clue revealed
- Show tooltip: "Reveal a clue first!"
- Highlight clue buttons with pulsing animation

**Recovery**:
- Wait for child to click a clue button
- Enable answer cards after first clue revealed
- Continue normal game flow

### Error Scenario 4: Pose Detection Failure (Pose Matching)

**Condition**: No landmarks detected in frame (child not visible, poor lighting, occlusion)

**Response**:
- Display message: "Can't see you! Step back into view"
- Show camera feed with red border indicator
- Similarity meter shows 0% with gray color
- Pause timeout counter while no detection

**Recovery**:
- Continue capturing frames and attempting detection
- Resume normal operation when landmarks detected again
- Timeout only counts time when child is visible
- No penalty for detection gaps

### Error Scenario 5: Pygame Initialization Failure

**Condition**: Display not available, audio system failure, or resource loading error

**Response**:
- Log detailed error message with exception details
- Attempt graceful degradation (e.g., disable audio if sound system fails)
- Return empty metrics dict: {}
- Display error to launcher: "Module failed to start"

**Recovery**:
- Launcher catches empty metrics and shows error screen
- Offer option to retry or return to module selection
- Log error for debugging purposes
- System remains stable, other modules unaffected

## Testing Strategy

### Unit Testing Approach

**Test Coverage Goals**: ≥80% code coverage for each module

**Key Test Cases**:

1. **Grab & Sort Tests**
   - `test_round_setup()`: Verify 3 objects and 2-3 bins created
   - `test_object_bin_collision()`: Test collision detection accuracy
   - `test_correct_placement()`: Verify correct category matching
   - `test_wrong_placement()`: Verify incorrect placement handling
   - `test_drag_state_management()`: Test drag start/update/end cycle
   - `test_metrics_calculation()`: Verify accuracy and count calculations
   - `test_category_rotation()`: Ensure all 4 categories used across rounds

2. **Who's That? Tests**
   - `test_riddle_loading()`: Verify 20 riddles load correctly
   - `test_clue_reveal()`: Test progressive clue revelation
   - `test_star_calculation()`: Verify star rating formula (4 - clues_used)
   - `test_answer_validation()`: Test correct/incorrect answer handling
   - `test_clue_uniqueness()`: Ensure clues can't be revealed twice
   - `test_metrics_aggregation()`: Verify avg_clues and accuracy calculations

3. **Pose Matching Tests**
   - `test_camera_initialization()`: Test camera setup and fallback
   - `test_landmark_extraction()`: Mock MediaPipe and test extraction
   - `test_similarity_calculation()`: Test cosine similarity with known poses
   - `test_normalization()`: Verify scale-invariant normalization
   - `test_match_threshold()`: Test 82% threshold detection
   - `test_quiz_mode_fallback()`: Verify fallback mode activation
   - `test_metrics_tracking()`: Test similarity averaging and best tracking

### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python)

**Properties to Test**:

1. **Grab & Sort Properties**
   - **Property**: Accuracy always in range [0, 100]
   - **Property**: objects_sorted = correct + (objects_sorted - correct)
   - **Property**: Round completion requires all 3 objects correctly placed
   - **Property**: Drag-drop is idempotent (same result if repeated)

2. **Who's That? Properties**
   - **Property**: Stars earned inversely proportional to clues used
   - **Property**: avg_clues always in range [1.0, 3.0]
   - **Property**: Riddle answer always in options list
   - **Property**: Clue revelation is monotonic (count never decreases)

3. **Pose Matching Properties**
   - **Property**: Similarity score always in range [0.0, 1.0]
   - **Property**: best_similarity ≥ avg_similarity
   - **Property**: Normalized landmarks are scale-invariant
   - **Property**: Match detection is consistent (same pose → same result)

**Example Hypothesis Test**:
```python
from hypothesis import given, strategies as st

@given(
    correct=st.integers(min_value=0, max_value=30),
    total=st.integers(min_value=1, max_value=30)
)
def test_accuracy_range(correct, total):
    """Property: Accuracy always in valid range."""
    if correct <= total:
        accuracy = (correct / total) * 100
        assert 0 <= accuracy <= 100
```

### Integration Testing Approach

**Integration Test Scenarios**:

1. **Launcher Integration**
   - Test module selection from launcher UI
   - Verify metrics returned to launcher correctly
   - Test session logging integration
   - Verify child profile loading

2. **Cross-Module Integration**
   - Test switching between modules without restart
   - Verify shared resources (fonts, colors) consistency
   - Test session logger across multiple modules
   - Verify metrics aggregation across sessions

3. **Hardware Integration** (Pose Matching)
   - Test with real camera hardware
   - Verify MediaPipe integration
   - Test camera release and re-initialization
   - Verify fallback mode triggers correctly

4. **End-to-End Workflow**
   - Complete game session from start to finish
   - Verify all metrics calculated correctly
   - Test pause/resume functionality
   - Verify clean exit and resource cleanup

## Performance Considerations

### Frame Rate Requirements

- **Target**: 60 FPS for Grab & Sort and Who's That?
- **Target**: 30 FPS for Pose Matching (camera-limited)
- **Optimization**: Use Pygame dirty rectangle updates for partial redraws
- **Optimization**: Cache rendered text surfaces and reuse

### Memory Management

- **Pose Matching**: Release camera resources immediately after module exit
- **All Modules**: Limit particle effects to 10 active instances
- **All Modules**: Unload unused assets between rounds
- **Optimization**: Use object pooling for frequently created objects (particles, cards)

### Latency Requirements

- **Drag Response**: < 16ms (1 frame at 60 FPS)
- **Click Response**: < 50ms for visual feedback
- **Pose Detection**: < 100ms from frame capture to similarity display
- **Camera Initialization**: < 2 seconds for startup

### Scalability

- **Grab & Sort**: Support up to 20 rounds without performance degradation
- **Who's That?**: Support riddle library expansion to 100+ riddles
- **Pose Matching**: Support 20+ target poses without memory issues

## Security Considerations

### Camera Privacy (Pose Matching)

- **Requirement**: No video recording or frame storage
- **Implementation**: Process frames in memory only, discard immediately
- **Implementation**: Display camera indicator when active
- **Implementation**: Release camera immediately on module exit
- **Requirement**: No network transmission of camera data

### Data Privacy

- **Requirement**: Child IDs are anonymized (no PII in metrics)
- **Implementation**: Metrics contain only gameplay statistics
- **Implementation**: Session logs stored locally only
- **Requirement**: No external API calls or data transmission

### Input Validation

- **Requirement**: Validate all child_id inputs (non-empty string)
- **Requirement**: Validate all mouse coordinates (within screen bounds)
- **Requirement**: Validate all riddle data (correct structure and types)
- **Implementation**: Use assertions and type hints throughout

## Dependencies

### Core Dependencies

- **Python**: 3.10+ (required for type hints and match statements)
- **Pygame**: 2.5.0+ (UI rendering, event handling, audio)
- **NumPy**: 1.24+ (numerical operations for pose calculations)

### Pose Matching Specific

- **MediaPipe**: 0.10+ (pose landmark extraction)
- **OpenCV**: 4.8+ (camera capture, image processing)

### Development Dependencies

- **pytest**: 7.4+ (unit testing)
- **hypothesis**: 6.82+ (property-based testing)
- **pytest-cov**: 4.1+ (coverage reporting)

### Optional Dependencies

- **pyttsx3**: 2.90+ (text-to-speech for accessibility, fallback available)

### Existing System Dependencies

- **PoseComparator**: Existing module in `modules/pose_matching/pose_comparator.py`
- **SessionLogger**: Existing module in `core/session_logger.py`
- **ChildProfile**: Existing module in `core/child_profile.py`
- **Launcher**: Existing `main.py` for module selection

### Asset Requirements

- **Fonts**: Shared fonts from `assets/fonts/` (consistent with launcher)
- **Colors**: Shared color palette from launcher theme
- **No External Assets**: All content generated programmatically (shapes, emojis, text)
