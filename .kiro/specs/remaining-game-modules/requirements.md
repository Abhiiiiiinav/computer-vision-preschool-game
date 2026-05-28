# Requirements Document: Remaining Game Modules

## 1. Introduction

### 1.1 Purpose
This document specifies the requirements for three educational game modules that complete the Smart Learning System: Grab & Sort (classification), Who's That? (deduction), and Pose Matching (gross motor skills). These modules target kindergarten children (ages 4-6) and integrate with the existing launcher system.

### 1.2 Scope
The system shall implement three standalone game modules that:
- Follow the established architecture pattern with `run(child_id: str) -> dict` entry point
- Use Pygame for UI rendering (1024×768 resolution)
- Generate all content programmatically without external assets
- Return metrics dictionaries for session tracking
- Integrate seamlessly with the existing launcher

### 1.3 Target Users
- **Primary Users**: Kindergarten children aged 4-6 years
- **Secondary Users**: Parents and educators monitoring progress
- **System Requirements**: Windows/Linux/Mac with Python 3.10+, webcam (optional for Pose Matching)

### 1.4 Definitions and Acronyms
- **FPS**: Frames Per Second
- **HUD**: Heads-Up Display
- **PoseComparator**: Existing module for pose landmark extraction and comparison
- **MediaPipe**: Google's ML framework for pose detection
- **Metrics Dict**: Dictionary containing game session statistics

## 2. Overall Description

### 2.1 Product Perspective
The three modules extend the existing Smart Learning System which already includes:
- Memory Game (card matching)
- Empathy Training (emotion identification)
- Reading Game (word spelling)

The new modules add:
- **Grab & Sort**: Classification and fine motor skills
- **Who's That?**: Deductive reasoning and attention
- **Pose Matching**: Gross motor skills and body awareness

### 2.2 Product Functions


**Grab & Sort Module**:
- Drag-and-drop object sorting into category bins
- 10 rounds with 3 objects per round
- Category rotation: colors, animals/plants, shapes, food groups
- Visual feedback for correct/incorrect placements
- Metrics tracking: accuracy, speed, error count

**Who's That? Module**:
- Progressive clue-based mystery object identification
- 20 built-in riddles (animals, fruits, community helpers)
- 3 clue types: habitat, sound, feature
- Star rating system (1-3 stars based on clues used)
- Metrics tracking: riddles solved, average clues used, accuracy

**Pose Matching Module**:
- Camera-based pose mirroring with real-time feedback
- 8 target poses with similarity scoring
- Real-time similarity meter (≥82% for success)
- Fallback quiz mode if camera unavailable
- Metrics tracking: poses matched, average similarity, best similarity

### 2.3 User Characteristics
- **Age**: 4-6 years old (kindergarten)
- **Technical Skill**: Minimal; can use mouse for clicking and dragging
- **Reading Level**: Pre-reader to early reader (visual cues emphasized)
- **Attention Span**: 5-10 minutes per game session
- **Motor Skills**: Developing fine and gross motor control

### 2.4 Constraints
- Must run on standard hardware (no GPU required)
- Camera optional (Pose Matching has fallback mode)
- No internet connection required
- No external asset files (all content programmatic)
- Must maintain 60 FPS for smooth interaction (30 FPS for camera mode)
- Session duration: 5-15 minutes per module

### 2.5 Assumptions and Dependencies
- Python 3.10+ installed
- Pygame 2.5.0+ available
- Webcam available for Pose Matching (optional)
- MediaPipe and OpenCV installed for Pose Matching
- Existing PoseComparator module functional
- Launcher system operational

## 3. Functional Requirements

### 3.1 Grab & Sort Module Requirements

#### 3.1.1 Game Initialization
**REQ-GS-001**: The system shall initialize a Pygame window at 1024×768 resolution
**REQ-GS-002**: The system shall load fonts with fallback support (Comic Sans MS → Arial Rounded MT Bold → Arial → Segoe UI)
**REQ-GS-003**: The system shall display a start screen with game instructions
**REQ-GS-004**: The system shall accept a child_id parameter for session tracking

#### 3.1.2 Round Generation
**REQ-GS-005**: The system shall generate exactly 10 rounds per game session
**REQ-GS-006**: Each round shall contain exactly 3 sortable objects
**REQ-GS-007**: Each round shall contain 2-3 category bins
**REQ-GS-008**: The system shall rotate through 4 categories: colors, animals/plants, shapes, food groups
**REQ-GS-009**: Each object's category shall match at least one bin in the round

#### 3.1.3 Drag-and-Drop Interaction
**REQ-GS-010**: The system shall detect mouse click on objects to initiate dragging
**REQ-GS-011**: Objects shall follow the mouse cursor during drag
**REQ-GS-012**: The system shall detect mouse release to end drag operation
**REQ-GS-013**: The system shall check for object-bin collision on release
**REQ-GS-014**: Objects released outside bins shall return to spawn position

#### 3.1.4 Validation and Feedback
**REQ-GS-015**: The system shall validate if dragged object matches bin category
**REQ-GS-016**: Correct placements shall trigger green flash animation on bin
**REQ-GS-017**: Incorrect placements shall trigger red shake animation on bin
**REQ-GS-018**: Incorrect placements shall return object to spawn position
**REQ-GS-019**: The system shall track correct placements, wrong attempts, and total objects sorted

#### 3.1.5 Metrics and Completion
**REQ-GS-020**: The system shall calculate accuracy as (correct / total_sorted × 100)
**REQ-GS-021**: The system shall track average time per object placement
**REQ-GS-022**: The system shall display game over screen after 10 rounds
**REQ-GS-023**: The system shall return metrics dict with keys: objects_sorted, correct, wrong_bins, accuracy, avg_time, rounds_completed

### 3.2 Who's That? Module Requirements

#### 3.2.1 Game Initialization
**REQ-WT-001**: The system shall initialize a Pygame window at 1024×768 resolution
**REQ-WT-002**: The system shall load 20 built-in riddles with clues and options
**REQ-WT-003**: The system shall display a start screen with game instructions
**REQ-WT-004**: The system shall randomize riddle order for each session

#### 3.2.2 Riddle Structure
**REQ-WT-005**: Each riddle shall have exactly 3 clues: habitat, sound, feature
**REQ-WT-006**: Each riddle shall have exactly 4 answer options
**REQ-WT-007**: The correct answer shall always be included in the 4 options
**REQ-WT-008**: Answer options shall be randomized for each riddle

#### 3.2.3 Clue Revelation
**REQ-WT-009**: The system shall display mystery object as dark silhouette initially
**REQ-WT-010**: The system shall provide 3 clickable clue buttons (habitat, sound, feature)
**REQ-WT-011**: Clicking a clue button shall reveal that clue's text
**REQ-WT-012**: Each clue can only be revealed once per riddle
**REQ-WT-013**: The system shall track which clues have been revealed

#### 3.2.4 Answer Selection
**REQ-WT-014**: The system shall display 4 answer cards with emoji icons and labels
**REQ-WT-015**: Answer cards shall be disabled until at least one clue is revealed
**REQ-WT-016**: Clicking an answer card shall validate the selection
**REQ-WT-017**: The system shall display feedback (correct/incorrect) with explanation

#### 3.2.5 Star Rating System
**REQ-WT-018**: The system shall award 3 stars if answer correct with 1 clue used
**REQ-WT-019**: The system shall award 2 stars if answer correct with 2 clues used
**REQ-WT-020**: The system shall award 1 star if answer correct with 3 clues used
**REQ-WT-021**: The system shall award 0 stars if answer incorrect

#### 3.2.6 Metrics and Completion
**REQ-WT-022**: The system shall track riddles solved, riddles attempted, and total stars
**REQ-WT-023**: The system shall calculate average clues used per riddle
**REQ-WT-024**: The system shall calculate accuracy as (solved / attempted × 100)
**REQ-WT-025**: The system shall return metrics dict with keys: riddles_solved, riddles_attempted, avg_clues_used, accuracy, total_stars

### 3.3 Pose Matching Module Requirements

#### 3.3.1 Game Initialization
**REQ-PM-001**: The system shall initialize a Pygame window at 1024×768 resolution
**REQ-PM-002**: The system shall attempt to initialize webcam and MediaPipe Pose
**REQ-PM-003**: If camera initialization fails, system shall switch to fallback quiz mode
**REQ-PM-004**: The system shall load 8 target poses with landmark data
**REQ-PM-005**: The system shall display split-screen layout: target pose (left) and camera feed (right)

#### 3.3.2 Camera and Pose Detection
**REQ-PM-006**: The system shall capture camera frames at minimum 30 FPS
**REQ-PM-007**: The system shall extract 33 MediaPipe pose landmarks from each frame
**REQ-PM-008**: The system shall use existing PoseComparator module for landmark extraction
**REQ-PM-009**: The system shall handle frames with no detected pose gracefully
**REQ-PM-010**: The system shall release camera resources on module exit

#### 3.3.3 Pose Comparison
**REQ-PM-011**: The system shall normalize landmarks relative to body size (shoulder width)
**REQ-PM-012**: The system shall extract 12 key landmarks (shoulders, elbows, wrists, hips, knees, ankles)
**REQ-PM-013**: The system shall calculate cosine similarity between live and target poses
**REQ-PM-014**: Similarity scores shall be in range [0.0, 1.0]
**REQ-PM-015**: The system shall consider similarity ≥0.82 as successful match

#### 3.3.4 Visual Feedback
**REQ-PM-016**: The system shall display target pose description and stick-figure diagram
**REQ-PM-017**: The system shall display live camera feed with landmark overlay
**REQ-PM-018**: The system shall display real-time similarity meter
**REQ-PM-019**: Similarity meter shall use color gradient: red (0-50%), yellow (50-80%), green (80-100%)
**REQ-PM-020**: The system shall display success feedback when similarity ≥82%

#### 3.3.5 Fallback Quiz Mode
**REQ-PM-021**: If camera unavailable, system shall display 4 pose images per round
**REQ-PM-022**: The system shall show pose description and ask child to select matching image
**REQ-PM-023**: Quiz mode shall track accuracy instead of similarity scores
**REQ-PM-024**: Quiz mode shall return modified metrics dict

#### 3.3.6 Timeout and Error Handling
**REQ-PM-025**: Each pose attempt shall have 30-second timeout
**REQ-PM-026**: Timeout shall pause when no pose detected in frame
**REQ-PM-027**: The system shall display "Can't see you!" message when no pose detected
**REQ-PM-028**: The system shall resume normal operation when pose detected again

#### 3.3.7 Metrics and Completion
**REQ-PM-029**: The system shall track poses attempted, poses matched, and similarity scores
**REQ-PM-030**: The system shall calculate average similarity across all attempts
**REQ-PM-031**: The system shall track best similarity achieved
**REQ-PM-032**: The system shall return metrics dict with keys: poses_attempted, poses_matched, avg_similarity, best_similarity, accuracy

## 4. Non-Functional Requirements

### 4.1 Performance Requirements

#### 4.1.1 Frame Rate
**REQ-PERF-001**: Grab & Sort and Who's That? shall maintain 60 FPS
**REQ-PERF-002**: Pose Matching shall maintain minimum 30 FPS in camera mode
**REQ-PERF-003**: UI interactions shall respond within 16ms (1 frame at 60 FPS)

#### 4.1.2 Latency
**REQ-PERF-004**: Drag-and-drop response time shall be <16ms
**REQ-PERF-005**: Click feedback shall appear within 50ms
**REQ-PERF-006**: Pose similarity calculation shall complete within 100ms per frame

#### 4.1.3 Resource Usage
**REQ-PERF-007**: Memory usage shall not exceed 500MB per module
**REQ-PERF-008**: Camera resources shall be released within 1 second of module exit
**REQ-PERF-009**: Modules shall support 20+ rounds without performance degradation

### 4.2 Usability Requirements

#### 4.2.1 User Interface
**REQ-UI-001**: All text shall use child-friendly fonts (Comic Sans MS preferred)
**REQ-UI-002**: UI elements shall be large enough for young children (minimum 70px buttons)
**REQ-UI-003**: Color schemes shall be high contrast and visually appealing
**REQ-UI-004**: Visual feedback shall be immediate and clear (animations, color changes)

#### 4.2.2 Accessibility
**REQ-UI-005**: Games shall be playable with mouse only (no keyboard required)
**REQ-UI-006**: Visual cues shall supplement text instructions
**REQ-UI-007**: Emoji icons shall be used for object representation
**REQ-UI-008**: Pose Matching shall provide fallback mode for camera-unavailable scenarios

#### 4.2.3 Error Messages
**REQ-UI-009**: Error messages shall be child-friendly and encouraging
**REQ-UI-010**: Technical errors shall be logged but not displayed to children
**REQ-UI-011**: Recovery options shall be clear and simple

### 4.3 Reliability Requirements

**REQ-REL-001**: Modules shall handle unexpected input gracefully (no crashes)
**REQ-REL-002**: Camera failures shall trigger fallback mode automatically
**REQ-REL-003**: Modules shall save progress before exit
**REQ-REL-004**: System shall recover from temporary resource unavailability

### 4.4 Security and Privacy Requirements

**REQ-SEC-001**: Camera frames shall be processed in memory only (no storage)
**REQ-SEC-002**: No video recording or frame saving shall occur
**REQ-SEC-003**: Camera indicator shall be visible when camera is active
**REQ-SEC-004**: Child IDs shall be anonymized (no PII in metrics)
**REQ-SEC-005**: No network transmission of gameplay data or camera feeds

### 4.5 Maintainability Requirements

**REQ-MAINT-001**: Code shall follow established architecture pattern from existing modules
**REQ-MAINT-002**: All functions shall have type hints and docstrings
**REQ-MAINT-003**: Code coverage shall be ≥80% for unit tests
**REQ-MAINT-004**: Modules shall be independently testable

### 4.6 Portability Requirements

**REQ-PORT-001**: Modules shall run on Windows, Linux, and macOS
**REQ-PORT-002**: Modules shall work with Python 3.10+
**REQ-PORT-003**: Camera support shall be optional (fallback mode available)
**REQ-PORT-004**: No platform-specific code outside compatibility layer

## 5. Interface Requirements

### 5.1 User Interfaces

#### 5.1.1 Common UI Elements
- Window size: 1024×768 pixels
- Gradient background (theme-specific colors)
- HUD bar at top (score, progress, time)
- Start screen with instructions
- Game over screen with statistics
- ESC key for exit

#### 5.1.2 Grab & Sort UI
- Objects at top of screen (draggable)
- Category bins at bottom (drop targets)
- Visual feedback on bins (green flash / red shake)
- Round counter and score display

#### 5.1.3 Who's That? UI
- Mystery silhouette at top center
- 3 clue buttons below silhouette
- Clue text display area
- 4 answer cards at bottom with emoji icons
- Star rating display

#### 5.1.4 Pose Matching UI
- Split screen: target pose (left) and camera feed (right)
- Target pose description and stick-figure diagram
- Live camera feed with landmark overlay
- Similarity meter with color gradient
- Success/failure feedback overlay

### 5.2 Hardware Interfaces

**REQ-HW-001**: Mouse input for clicking and dragging
**REQ-HW-002**: Webcam (USB or built-in) for Pose Matching
**REQ-HW-003**: Display output at 1024×768 minimum resolution
**REQ-HW-004**: Audio output (optional, for sound effects)

### 5.3 Software Interfaces

**REQ-SW-001**: Integration with existing launcher via `run(child_id: str) -> dict`
**REQ-SW-002**: Integration with SessionLogger for metrics storage
**REQ-SW-003**: Integration with ChildProfile for user data
**REQ-SW-004**: Integration with PoseComparator for pose detection (Pose Matching)

### 5.4 Communication Interfaces

**REQ-COM-001**: No network communication required
**REQ-COM-002**: Local file system access for session logs
**REQ-COM-003**: Camera device access (Pose Matching only)

## 6. System Features

### 6.1 Grab & Sort Features

**Feature 1: Drag-and-Drop Sorting**
- Priority: High
- Description: Children drag objects into correct category bins
- Stimulus: Mouse click on object, drag, release over bin
- Response: Visual feedback (green/red), score update, object placement/return

**Feature 2: Category Rotation**
- Priority: Medium
- Description: Game cycles through 4 categories across 10 rounds
- Stimulus: Round completion
- Response: New round with different category

**Feature 3: Performance Tracking**
- Priority: High
- Description: System tracks accuracy, speed, and errors
- Stimulus: Each object placement
- Response: Metrics updated, displayed at game end

### 6.2 Who's That? Features

**Feature 1: Progressive Clue Revelation**
- Priority: High
- Description: Children reveal clues one at a time to identify mystery object
- Stimulus: Click on clue button
- Response: Clue text displayed, button disabled

**Feature 2: Star Rating System**
- Priority: Medium
- Description: Fewer clues used = more stars earned
- Stimulus: Correct answer selection
- Response: Stars awarded (1-3), displayed with feedback

**Feature 3: Riddle Library**
- Priority: High
- Description: 20 built-in riddles covering animals, fruits, community helpers
- Stimulus: Game start, riddle completion
- Response: Next riddle loaded and displayed

### 6.3 Pose Matching Features

**Feature 1: Real-Time Pose Comparison**
- Priority: High
- Description: Live camera feed with similarity scoring
- Stimulus: Camera frame capture
- Response: Landmarks extracted, similarity calculated, meter updated

**Feature 2: Similarity Meter**
- Priority: High
- Description: Visual meter showing match quality (0-100%)
- Stimulus: Pose similarity calculation
- Response: Meter fills, color changes (red→yellow→green)

**Feature 3: Fallback Quiz Mode**
- Priority: Medium
- Description: Image-based pose selection if camera unavailable
- Stimulus: Camera initialization failure
- Response: Quiz mode activated, 4 pose images displayed

## 7. Data Requirements

### 7.1 Grab & Sort Data

**Category Data**:
- Colors: red, blue, green, yellow, orange, purple
- Animals: cat, dog, bird, fish, elephant, lion
- Plants: tree, flower, grass, cactus
- Shapes: circle, square, triangle, rectangle, star
- Food Groups: fruits, vegetables, grains, proteins

**Object Properties**:
- name: string
- category: string
- color: RGB tuple
- position: (x, y) coordinates

### 7.2 Who's That? Data

**Riddle Structure**:
- riddle_id: unique identifier
- answer: correct answer string
- clues: dict with habitat, sound, feature keys
- options: list of 4 answer strings

**Example Riddles**:
- Elephant: habitat="Africa/Asia", sound="trumpet", feature="long trunk"
- Apple: habitat="trees", sound="crunch", feature="red/green fruit"
- Firefighter: habitat="fire station", sound="siren", feature="helps people"

### 7.3 Pose Matching Data

**Pose Structure**:
- pose_name: string (e.g., "Star Jump", "Tree Pose")
- description: text description for children
- target_landmarks: 12 normalized (x, y) keypoints
- difficulty: easy/medium/hard

**Target Poses** (8 total):
- Star Jump, Tree Pose, Arms Up, T-Pose, Warrior Pose, Sitting, Standing, Hands on Hips

### 7.4 Metrics Data

**Common Metrics**:
- child_id: string
- module_name: string
- session_start: timestamp
- session_end: timestamp
- score: integer
- accuracy: float (0-100)
- duration_seconds: float

**Module-Specific Metrics**:
- Grab & Sort: objects_sorted, correct, wrong_bins, avg_time
- Who's That?: riddles_solved, avg_clues_used, total_stars
- Pose Matching: poses_attempted, poses_matched, avg_similarity, best_similarity

## 8. Acceptance Criteria

### 8.1 Grab & Sort Acceptance Criteria

**AC-GS-001**: Game runs standalone via `python -c "from modules.grab_sort.grab_sort_game import run; run('test')"`
**AC-GS-002**: 10 rounds complete with 3 objects each
**AC-GS-003**: Drag-and-drop works smoothly with visual feedback
**AC-GS-004**: Accuracy calculation is correct: (correct / total × 100)
**AC-GS-005**: Metrics dict contains all required keys
**AC-GS-006**: ESC key exits cleanly to launcher

### 8.2 Who's That? Acceptance Criteria

**AC-WT-001**: Game runs standalone via `python -c "from modules.whos_that.whos_that_game import run; run('test')"`
**AC-WT-002**: 20 riddles load correctly with all clues and options
**AC-WT-003**: Clue revelation works progressively (1-3 clues)
**AC-WT-004**: Star rating calculates correctly (4 - clues_used)
**AC-WT-005**: Answer validation works for correct and incorrect selections
**AC-WT-006**: Metrics dict contains all required keys

### 8.3 Pose Matching Acceptance Criteria

**AC-PM-001**: Game runs standalone via `python -c "from modules.pose_matching.pose_game import run; run('test')"`
**AC-PM-002**: Camera initializes successfully or falls back to quiz mode
**AC-PM-003**: Pose detection works with MediaPipe landmarks
**AC-PM-004**: Similarity calculation returns values in [0.0, 1.0]
**AC-PM-005**: Match threshold (82%) triggers success feedback
**AC-PM-006**: Camera resources release properly on exit
**AC-PM-007**: Fallback quiz mode works when camera unavailable

### 8.4 Integration Acceptance Criteria

**AC-INT-001**: All modules callable from launcher
**AC-INT-002**: Metrics returned correctly to launcher
**AC-INT-003**: Session logging works for all modules
**AC-INT-004**: Consistent UI theme across all modules
**AC-INT-005**: No memory leaks after multiple sessions

## 9. Appendices

### 9.1 Glossary

- **Cosine Similarity**: Mathematical measure of similarity between two vectors (0=different, 1=identical)
- **Landmark**: Key point on human body detected by MediaPipe (e.g., shoulder, elbow, wrist)
- **Normalization**: Scaling coordinates to be size-invariant (relative to body dimensions)
- **Pygame**: Python library for game development and multimedia applications
- **MediaPipe**: Google's ML framework for real-time perception tasks

### 9.2 References

- Pygame Documentation: https://www.pygame.org/docs/
- MediaPipe Pose: https://google.github.io/mediapipe/solutions/pose.html
- Existing module implementations: modules/memory_game/, modules/empathy_training/, modules/reading/
- Implementation plan: implementation_plan.md

### 9.3 Revision History

| Version | Date | Author | Description |
|---------|------|--------|-------------|
| 1.0 | 2024 | System | Initial requirements derived from design document |
