# System Design Document — Complete

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Phase 2 Deliverable (Days 8–14)**  
**Version:** 1.0

---

## 1. System Architecture (Day 8)

### 1.1 High-Level Architecture

```mermaid
graph LR
    subgraph Input
        CAM["📷 Camera"]
    end
    
    subgraph "Vision Pipeline"
        PRE["🔧 Preprocessor"]
        DET["🎯 Ball Detector"]
        TRK["📍 Ball Tracker"]
        IMP["💥 Impact Detector"]
    end
    
    subgraph "Mapping Pipeline"
        CAL["📐 Calibration Manager"]
        MAP["🗺️ Coordinate Mapper"]
        GRD["📊 Grid Manager"]
    end
    
    subgraph "Game Engine"
        QST["❓ Question Engine"]
        SCR["🏆 Score Manager"]
        SES["🎮 Session Controller"]
    end
    
    subgraph Output
        VIS["🖥️ Visual Feedback"]
        AUD["🔊 Audio Feedback"]
    end
    
    CAM --> PRE --> DET --> TRK --> IMP
    IMP --> MAP
    CAL --> MAP --> GRD
    GRD --> SES
    QST --> SES
    SES --> SCR
    SES --> VIS
    SES --> AUD
```

### 1.2 Module Interfaces

| Module | Class | Input | Output | Dependencies |
|---|---|---|---|---|
| Camera | `CameraManager` | camera_id, resolution | `np.ndarray` (frame) | OpenCV |
| Preprocessor | `FramePreprocessor` | raw frame | blurred HSV frame, binary mask | OpenCV, NumPy |
| Detector | `BallDetector` | binary mask | centroid `(x, y)`, radius, contour | OpenCV |
| Tracker | `BallTracker` | centroid stream | smoothed position, velocity, trajectory | NumPy, collections |
| Impact | `ImpactDetector` | velocity stream | impact event `(x, y, timestamp)` | time |
| Calibration | `CalibrationManager` | reference point pairs | homography matrix `(3×3)` | OpenCV |
| Mapper | `CoordinateMapper` | camera `(x, y)`, homography | projection `(x, y)` | OpenCV, NumPy |
| Grid | `GridManager` | projection `(x, y)`, grid config | cell `(row, col)`, cell_id | NumPy |
| Questions | `QuestionEngine` | category, difficulty | question dict, options, correct_id | JSON |
| Scoring | `ScoreManager` | answer correctness | score, streak, stats | — |
| Session | `SessionController` | user actions, game events | state transitions, game flow | All modules |
| Feedback | `FeedbackRenderer` | answer result, score | visual display, audio playback | OpenCV, Pygame |

### 1.3 Data Flow Summary

```
Camera Frame (BGR, 1280×720)
    → GaussianBlur (11×11)
    → BGR→HSV Conversion
    → inRange() → Binary Mask
    → Erosion + Dilation → Cleaned Mask
    → findContours() → Largest Contour
    → moments() → Centroid (cx, cy)
    → Moving Average → Smoothed Position
    → Velocity Calculation → Impact Detection
    → Homography Transform → Projection (px, py)
    → Grid Lookup → Cell (row, col)
    → Answer Evaluation → Correct/Incorrect
    → Visual Feedback + Audio Feedback
```

---

## 2. Use Case Diagram (Day 9)

```mermaid
graph TB
    subgraph Actors
        CHILD["👧 Child<br/>(Player)"]
        TEACHER["👩‍🏫 Teacher<br/>(Admin)"]
        SYSTEM["🖥️ System<br/>(Camera + Engine)"]
    end
    
    subgraph "Use Cases"
        UC1["🎯 Throw Ball at Grid"]
        UC2["👀 View Question"]
        UC3["🔊 Receive Feedback"]
        UC4["📊 View Score"]
        UC5["⚙️ Configure Game"]
        UC6["📂 Select Category"]
        UC7["🎚️ Set Difficulty"]
        UC8["📐 Calibrate System"]
        UC9["📝 Review Session History"]
        UC10["🎮 Start/Pause/End Session"]
        UC11["📷 Detect Ball"]
        UC12["🗺️ Map to Grid Cell"]
        UC13["✅ Evaluate Answer"]
    end
    
    CHILD --> UC1
    CHILD --> UC2
    CHILD --> UC3
    CHILD --> UC4
    
    TEACHER --> UC5
    TEACHER --> UC6
    TEACHER --> UC7
    TEACHER --> UC8
    TEACHER --> UC9
    TEACHER --> UC10
    
    SYSTEM --> UC11
    SYSTEM --> UC12
    SYSTEM --> UC13
    
    UC1 -.->|"«triggers»"| UC11
    UC11 -.->|"«triggers»"| UC12
    UC12 -.->|"«triggers»"| UC13
    UC13 -.->|"«triggers»"| UC3
    
    UC5 -.->|"«include»"| UC6
    UC5 -.->|"«include»"| UC7
```

### Use Case Descriptions

| UC# | Name | Actor | Description | Precondition | Postcondition |
|---|---|---|---|---|---|
| UC1 | Throw Ball | Child | Child throws ball at a projected grid cell | Game is active, question displayed | Ball detected by system |
| UC2 | View Question | Child | Child sees question + options on projection | Session started, question loaded | Child reads and decides |
| UC3 | Receive Feedback | Child | Child sees/hears correct or incorrect feedback | Answer evaluated | Feedback displayed 2s |
| UC4 | View Score | Child | Child sees running score on display | At least 1 question answered | Score visible |
| UC5 | Configure Game | Teacher | Teacher sets category, difficulty, questions | System powered on | Config saved |
| UC6 | Select Category | Teacher | Choose: Colors, Animals, Fruits, Vegetables | Config mode active | Category set |
| UC7 | Set Difficulty | Teacher | Choose: Easy, Medium, Hard | Config mode active | Difficulty set |
| UC8 | Calibrate System | Teacher | Run calibration wizard for camera-projection mapping | Camera connected | Homography saved |
| UC9 | Review History | Teacher | View past session scores and stats | At least 1 session completed | Stats displayed |
| UC10 | Control Session | Teacher | Start, pause, resume, or end a game session | System ready | State changed |
| UC11 | Detect Ball | System | Camera captures and detects ball position | Camera active | Centroid computed |
| UC12 | Map to Grid | System | Transform camera coords to grid cell | Calibrated, centroid available | Cell (row,col) returned |
| UC13 | Evaluate Answer | System | Compare selected cell to correct answer | Cell mapped, question active | Result determined |

---

## 3. Data Flow Diagrams (Day 10)

### 3.1 Context Diagram (Level 0 DFD)

```mermaid
graph LR
    CHILD["👧 Child"] -->|"Ball throw"| SYS["🎮 Educational<br/>Game System"]
    TEACHER["👩‍🏫 Teacher"] -->|"Config, commands"| SYS
    CAM["📷 Camera"] -->|"Video frames"| SYS
    
    SYS -->|"Visual + Audio feedback"| CHILD
    SYS -->|"Scores, session history"| TEACHER
    SYS -->|"Grid overlay, questions"| PROJ["📽️ Projector/<br/>Display"]
```

### 3.2 Level 1 DFD

```mermaid
graph TB
    CAM["📷 Camera"] -->|"Raw frames"| P1["1.0<br/>Capture &<br/>Preprocess"]
    P1 -->|"Cleaned mask"| P2["2.0<br/>Detect &<br/>Track Ball"]
    P2 -->|"Centroid, velocity"| P3["3.0<br/>Detect<br/>Impact"]
    P3 -->|"Impact (x,y)"| P4["4.0<br/>Map to<br/>Grid Cell"]
    
    D1[("📐 Calibration<br/>Config")] -->|"Homography matrix"| P4
    P4 -->|"Cell (row,col)"| P5["5.0<br/>Game<br/>Engine"]
    
    D2[("❓ Question<br/>Bank")] -->|"Questions + options"| P5
    
    TEACHER["👩‍🏫 Teacher"] -->|"Category, difficulty"| P5
    TEACHER -->|"Reference points"| P6["6.0<br/>Calibrate"]
    P6 -->|"Homography matrix"| D1
    
    P5 -->|"Answer result"| P7["7.0<br/>Render<br/>Feedback"]
    P5 -->|"Score data"| D3[("📊 Score<br/>Log")]
    
    P7 -->|"Visual display"| DISPLAY["🖥️ Display"]
    P7 -->|"Audio"| SPEAKER["🔊 Speaker"]
    
    D3 -->|"Session history"| TEACHER
```

### Data Store Definitions

| Store | Format | Content | Access |
|---|---|---|---|
| Calibration Config | `.npy` / `.npz` | Homography matrix, reference points | Read by Mapper, written by Calibrator |
| Question Bank | `.json` files | Questions, options, correct answers per category | Read by QuestionEngine |
| Score Log | `.csv` | Session ID, timestamp, question, answer, score | Written by ScoreManager, read by Teacher |
| Config | `config.py` | All tunable parameters | Read by all modules |

---

## 4. Activity Diagram (Day 11)

### 4.1 Gameplay Workflow

```mermaid
graph TD
    START(["▶️ START"]) --> INIT["Initialize System<br/>(Camera, Config)"]
    INIT --> CAL_CHECK{"Calibration<br/>exists?"}
    CAL_CHECK -->|No| CALIBRATE["Run Calibration<br/>Wizard"]
    CALIBRATE --> SAVE_CAL["Save Homography<br/>Matrix"]
    SAVE_CAL --> CONFIG
    CAL_CHECK -->|Yes| CONFIG["Teacher Configures<br/>(Category, Difficulty)"]
    CONFIG --> START_SESSION["Start Session"]
    
    START_SESSION --> LOAD_Q["Load Question<br/>from Bank"]
    LOAD_Q --> DISPLAY_Q["Display Question<br/>+ Options on Grid"]
    DISPLAY_Q --> WAIT["Wait for<br/>Ball Throw"]
    
    WAIT --> DETECT{"Ball<br/>Detected?"}
    DETECT -->|No| TIMEOUT{"Question<br/>Timed Out?"}
    TIMEOUT -->|No| WAIT
    TIMEOUT -->|Yes| SKIP["Skip Question<br/>(No Points)"]
    SKIP --> MORE_Q
    
    DETECT -->|Yes| TRACK["Track Ball<br/>Movement"]
    TRACK --> IMPACT{"Impact<br/>Detected?"}
    IMPACT -->|No| TRACK
    IMPACT -->|Yes| MAP["Map Impact<br/>to Grid Cell"]
    
    MAP --> EVALUATE{"Answer<br/>Correct?"}
    EVALUATE -->|"✅ Yes"| CORRECT["Green Highlight<br/>+ Chime Sound<br/>+ Add Points"]
    EVALUATE -->|"❌ No"| INCORRECT["Red Highlight<br/>+ Gentle Tone<br/>+ Show Correct"]
    
    CORRECT --> UPDATE["Update Score<br/>& Streak"]
    INCORRECT --> UPDATE
    UPDATE --> MORE_Q{"More<br/>Questions?"}
    
    MORE_Q -->|Yes| LOAD_Q
    MORE_Q -->|No| END_SESSION["End Session"]
    END_SESSION --> SHOW_SCORE["Display Final<br/>Score & Stats"]
    SHOW_SCORE --> SAVE["Save Session<br/>to Log"]
    SAVE --> AGAIN{"Play<br/>Again?"}
    AGAIN -->|Yes| CONFIG
    AGAIN -->|No| STOP(["⏹️ END"])
```

### 4.2 State Machine — Detection Pipeline

```mermaid
stateDiagram-v2
    [*] --> IDLE: System Ready
    IDLE --> SCANNING: Session Started
    SCANNING --> BALL_DETECTED: Ball in frame
    BALL_DETECTED --> TRACKING: Track movement
    TRACKING --> BALL_DETECTED: Still moving
    TRACKING --> IMPACT_TRIGGERED: Velocity drop
    TRACKING --> SCANNING: Ball lost > 5 frames
    IMPACT_TRIGGERED --> COOLDOWN: Log impact
    COOLDOWN --> SCANNING: Debounce timer expires (500ms)
```

---

## 5. Camera & Calibration Design (Day 12)

### 5.1 Physical Layout

```
         ┌─────────────────────────────────┐
         │      PROJECTION SURFACE          │
         │         (Wall/Screen)            │
         │                                  │
         │    ┌───┬───┬───┐                 │
         │    │ A │ B │ C │  ← 3×3 Grid     │
         │    ├───┼───┼───┤      (projected) │
         │    │ D │ E │ F │                  │
         │    ├───┼───┼───┤                  │
         │    │ G │ H │ I │                  │
         │    └───┴───┴───┘                  │
         │                                  │
         └─────────────────────────────────┘
                       ↑
                  1.5–2m distance
                       ↑
              ┌─────────────┐
              │ 📷 CAMERA    │  ← On tripod or shelf
              │ (angled up)  │     at ~1m height
              └─────────────┘
                       ↑
                  1–2m distance
                       ↑
              ┌─────────────┐
              │ 👧 CHILD     │  ← Standing/throwing zone
              │ (Player)     │
              └─────────────┘
```

### 5.2 Calibration Workflow

```mermaid
graph LR
    S1["1. Display 4<br/>reference markers<br/>on surface"] --> S2["2. Child/Teacher<br/>throws ball at<br/>each marker"]
    S2 --> S3["3. System records<br/>camera coords for<br/>each hit"]
    S3 --> S4["4. Compute<br/>homography<br/>matrix"]
    S4 --> S5["5. Verify with<br/>test throws"]
    S5 --> S6{"Error<br/>< 2cm?"}
    S6 -->|Yes| S7["✅ Save matrix<br/>to file"]
    S6 -->|No| S1
```

### 5.3 Lighting Requirements

| Requirement | Specification |
|---|---|
| Primary lighting | Indirect fluorescent or LED — no direct sunlight |
| Min illumination | ~100 lux (standard classroom) |
| Max illumination | ~500 lux (avoid glare on surface) |
| Uniformity | Even lighting across projection surface |
| Controllable | Blinds/curtains available for windows |

---

## 6. Grid Mapping Design (Day 13)

### 6.1 Grid Geometry

```
    Grid Width (W)
    ←───────────────→
    
    ┌───────┬───────┬───────┐ ↑
    │       │       │       │ │
    │ (0,0) │ (0,1) │ (0,2) │ │ Cell Height
    │       │       │       │ │ = H / rows
    ├───────┼───────┼───────┤ ↓
    │       │       │       │
    │ (1,0) │ (1,1) │ (1,2) │  Grid Height (H)
    │       │       │       │
    ├───────┼───────┼───────┤
    │       │       │       │
    │ (2,0) │ (2,1) │ (2,2) │
    │       │       │       │
    └───────┴───────┴───────┘
    
    Cell (row, col) = (y // cell_h, x // cell_w)
    cell_w = W / cols
    cell_h = H / rows
```

### 6.2 Boundary Tolerance

```
    ┌──────────────────────┐
    │    ┌──────────────┐  │
    │    │              │  │ ← Inner zone (definite hit)
    │    │   CELL (r,c) │  │
    │    │              │  │
    │    └──────────────┘  │
    │                      │ ← Tolerance zone (±10% of cell width)
    └──────────────────────┘   → Use "nearest cell center" logic
```

### 6.3 Mapping Formula

```python
def get_cell(x: float, y: float, grid_w: float, grid_h: float,
             rows: int = 3, cols: int = 3) -> tuple[int, int]:
    """Map projection coordinate to grid cell."""
    cell_w = grid_w / cols
    cell_h = grid_h / rows
    col = int(x / cell_w)
    row = int(y / cell_h)
    # Clamp to valid range
    col = max(0, min(col, cols - 1))
    row = max(0, min(row, rows - 1))
    return (row, col)
```

### 6.4 Configurable Grid Sizes

| Difficulty | Grid | Cells | Options per Question |
|---|---|---|---|
| Easy | 2×2 | 4 | 4 (fewer distractors) |
| Medium | 3×3 | 9 | 3–4 + empty cells |
| Hard | 3×3 | 9 | More distractors, timed |

---

## 7. Class Diagram

```mermaid
classDiagram
    class CameraManager {
        -camera_id: int
        -cap: VideoCapture
        -width: int
        -height: int
        +__init__(camera_id, width, height)
        +read_frame() np.ndarray
        +is_opened() bool
        +release() void
    }
    
    class FramePreprocessor {
        -blur_kernel: tuple
        -morph_kernel: np.ndarray
        +preprocess(frame) np.ndarray
        +create_mask(hsv_frame, color) np.ndarray
    }
    
    class BallDetector {
        -min_area: int
        -max_area: int
        +detect(mask) tuple
        +get_centroid(contour) tuple
        +get_enclosing_circle(contour) tuple
    }
    
    class BallTracker {
        -buffer: deque
        -smoothing_window: int
        +update(centroid) tuple
        +get_velocity() float
        +get_trajectory() list
        +reset() void
    }
    
    class ImpactDetector {
        -velocity_threshold: float
        -debounce_duration: float
        -last_trigger_time: float
        +check_impact(velocity) bool
        +get_impact_position() tuple
    }
    
    class CalibrationManager {
        -ref_points_cam: list
        -ref_points_proj: list
        -homography: np.ndarray
        +add_reference_point(cam_pt, proj_pt) void
        +compute_homography() np.ndarray
        +save(filepath) void
        +load(filepath) np.ndarray
    }
    
    class CoordinateMapper {
        -homography: np.ndarray
        +transform_point(x, y) tuple
    }
    
    class GridManager {
        -rows: int
        -cols: int
        -width: float
        -height: float
        -tolerance: float
        +get_cell(x, y) tuple
        +draw_grid(frame) np.ndarray
    }
    
    class QuestionEngine {
        -questions: list
        -current_index: int
        -asked: set
        +load_questions(category, difficulty) void
        +get_next_question() dict
        +check_answer(cell_id) bool
    }
    
    class ScoreManager {
        -score: int
        -streak: int
        -history: list
        +add_correct() void
        +add_incorrect() void
        +get_score() int
        +get_stats() dict
        +save_session(filepath) void
    }
    
    class SessionController {
        -state: str
        -camera: CameraManager
        -detector: BallDetector
        -tracker: BallTracker
        -grid: GridManager
        -questions: QuestionEngine
        -scorer: ScoreManager
        +start() void
        +pause() void
        +resume() void
        +end() void
        +run_frame() void
    }
    
    CameraManager --> FramePreprocessor : feeds frames
    FramePreprocessor --> BallDetector : feeds mask
    BallDetector --> BallTracker : feeds centroid
    BallTracker --> ImpactDetector : feeds velocity
    ImpactDetector --> CoordinateMapper : feeds impact pos
    CalibrationManager --> CoordinateMapper : provides homography
    CoordinateMapper --> GridManager : feeds proj coords
    GridManager --> SessionController : feeds cell ID
    QuestionEngine --> SessionController : feeds questions
    SessionController --> ScoreManager : feeds results
```

---

## 8. Requirement Traceability Matrix

| Requirement | Module/Class | Test Case |
|---|---|---|
| FR-01 (30 FPS capture) | `CameraManager` | TC-03 |
| FR-02 (Camera error handling) | `CameraManager` | TC-02 |
| FR-04 (HSV detection) | `FramePreprocessor` | TC-05 |
| FR-06 (Centroid extraction) | `BallDetector` | TC-05, TC-06 |
| FR-08 (Frame tracking) | `BallTracker` | TC-10 |
| FR-11 (Impact detection) | `ImpactDetector` | TC-13 |
| FR-12 (Debounce) | `ImpactDetector` | TC-14 |
| FR-15 (Homography) | `CalibrationManager` | TC-16 |
| FR-16 (Coord mapping) | `CoordinateMapper` | TC-17 |
| FR-19 (Grid cell mapping) | `GridManager` | TC-18 |
| FR-21 (Question loading) | `QuestionEngine` | TC-20 |
| FR-26 (Scoring) | `ScoreManager` | TC-22 |
| FR-29 (Visual feedback) | `FeedbackRenderer` | TC-26 |
| FR-30 (Audio feedback) | `FeedbackRenderer` | TC-26 |
| FR-32 (Session lifecycle) | `SessionController` | TC-26 |

---

## Revision History

| Version | Date | Changes |
|---|---|---|
| 1.0 | Phase 2 | Full system design with all UML diagrams |
