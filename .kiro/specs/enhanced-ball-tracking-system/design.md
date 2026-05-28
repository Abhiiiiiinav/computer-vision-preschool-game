# Design Document: Enhanced Ball Tracking System

## Overview

The Enhanced Ball Tracking System is a real-time computer vision application that tracks a colored ball thrown at a projected 3×3 grid surface and identifies which grid cell the ball lands in. The system is designed for interactive educational games in classroom environments where children throw a ball at a projection screen to answer questions.

The system architecture follows a modular pipeline design with clear separation of concerns:

1. **Camera Module** - Captures video frames from a webcam at 30+ FPS
2. **Detection Module** - Identifies ball position using HSV color segmentation
3. **Tracking Module** - Maintains trajectory history and calculates velocity
4. **Impact Detector** - Determines when the ball has landed and stopped moving
5. **Calibration Module** - Transforms camera coordinates to projected surface coordinates
6. **Grid Mapper** - Maps impact positions to 3×3 grid cell indices
7. **Game Interface** - Publishes events to the educational game application
8. **Configuration Manager** - Handles persistent storage of calibration and parameters

The system prioritizes real-time performance (<50ms total latency), reliability (error recovery), and maintainability (modular design with clear interfaces).

## Architecture

### System Architecture Diagram

```mermaid
graph TB
    Camera[Camera Module] -->|Raw Frames| Detection[Detection Module]
    Detection -->|Ball Centroid| Tracking[Tracking Module]
    Tracking -->|Position + Velocity| Impact[Impact Detector]
    Impact -->|Impact Position| Calibration[Calibration Module]
    Calibration -->|Transformed Coords| Grid[Grid Mapper]
    Grid -->|Grid Index| Game[Game Interface]
    
    Config[Configuration Manager] -.->|HSV Params| Detection
    Config -.->|Homography Matrix| Calibration
    Config -.->|Resolution| Camera
    Config -.->|Debounce Period| Impact
    
    Debug[Debug Visualizer] -.->|Overlay| Camera
    Debug -.->|Trajectory| Tracking
    Debug -.->|Grid Lines| Grid
    
    Game -->|Events| External[External Game Logic]
    
    style Camera fill:#e1f5ff
    style Detection fill:#e1f5ff
    style Tracking fill:#e1f5ff
    style Impact fill:#fff4e1
    style Calibration fill:#fff4e1
    style Grid fill:#fff4e1
    style Game fill:#e8f5e9
    style Config fill:#f3e5f5
    style Debug fill:#fce4ec
```

### Threading Model

The system uses a multi-threaded architecture to achieve real-time performance:

- **Main Thread**: Orchestrates the processing pipeline (Detection → Tracking → Impact → Calibration → Grid → Game)
- **Camera Thread**: Continuously captures frames from the webcam and places them in a thread-safe queue
- **Debug Thread** (optional): Renders visualization overlays without blocking the main processing pipeline

Thread synchronization uses:
- Thread-safe queue for frame passing (max size: 2 frames to prevent memory buildup)
- Mutex locks for shared state (trajectory history, configuration parameters)
- Atomic flags for shutdown signaling

### Data Flow

1. Camera thread captures frame → places in queue
2. Main thread retrieves frame from queue
3. Detection module processes frame → returns centroid or null
4. If centroid detected:
   - Tracking module updates trajectory and calculates velocity
   - Impact detector checks for landing condition
   - If impact confirmed:
     - Calibration module transforms coordinates
     - Grid mapper determines cell index
     - Game interface publishes event
5. If debug enabled: Debug thread renders visualization
6. Loop continues at 30+ FPS

## Components and Interfaces

### Camera Module

**Responsibility**: Initialize webcam, capture frames at target FPS, handle camera errors

**Interface**:
```python
class CameraModule:
    def __init__(self, camera_index: int, resolution: Tuple[int, int], fps: int)
    def start(self) -> bool
    def get_frame(self) -> Optional[np.ndarray]
    def stop(self) -> None
    def is_running(self) -> bool
    def reinitialize(self) -> bool
```

**Key Methods**:
- `start()`: Initializes webcam, starts capture thread, returns success status
- `get_frame()`: Returns most recent frame from queue (non-blocking), or None if unavailable
- `stop()`: Signals shutdown, joins capture thread, releases camera resources
- `reinitialize()`: Attempts to reconnect to camera after failure

**Implementation Details**:
- Uses OpenCV `cv2.VideoCapture` for camera access
- Capture thread runs continuously, placing frames in `queue.Queue(maxsize=2)`
- Tracks consecutive failure count; triggers reinitialize after 5 failures
- Resizes frames to configured resolution immediately after capture
- Timeout: 3 seconds for initialization, 5 seconds between reconnection attempts

### Detection Module

**Responsibility**: Detect ball presence and position using HSV color segmentation

**Interface**:
```python
class DetectionModule:
    def __init__(self, hsv_lower: np.ndarray, hsv_upper: np.ndarray, 
                 min_contour_area: int)
    def detect(self, frame: np.ndarray) -> Optional[Tuple[int, int]]
    def update_hsv_range(self, hsv_lower: np.ndarray, hsv_upper: np.ndarray) -> None
```

**Key Methods**:
- `detect(frame)`: Returns ball centroid (x, y) or None if not detected
- `update_hsv_range()`: Updates HSV thresholds for runtime calibration

**Algorithm**:
1. Convert BGR frame to HSV: `cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)`
2. Apply color threshold: `cv2.inRange(hsv_frame, lower, upper)` → binary mask
3. Morphological operations:
   - Erosion: `cv2.erode(mask, kernel=3x3, iterations=2)` - removes noise
   - Dilation: `cv2.dilate(mask, kernel=3x3, iterations=2)` - restores ball size
4. Find contours: `cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)`
5. Filter contours by area (min_contour_area threshold)
6. Select largest contour
7. Calculate centroid: `cv2.moments()` → `(M10/M00, M01/M00)`

**Performance Target**: <15ms per frame

### Tracking Module

**Responsibility**: Maintain trajectory history, smooth positions, calculate velocity

**Interface**:
```python
class TrackingModule:
    def __init__(self, history_size: int = 30, smoothing_window: int = 5)
    def update(self, position: Optional[Tuple[int, int]]) -> None
    def get_smoothed_position(self) -> Optional[Tuple[float, float]]
    def get_velocity(self) -> Optional[Tuple[float, float]]
    def get_trajectory(self) -> List[Tuple[int, int]]
    def clear(self) -> None
```

**Key Methods**:
- `update(position)`: Adds new position to history, increments null counter if None
- `get_smoothed_position()`: Returns moving average of recent positions
- `get_velocity()`: Returns velocity vector (pixels/frame) based on recent positions
- `clear()`: Resets trajectory history

**Data Structures**:
- `trajectory`: `collections.deque(maxlen=30)` - circular buffer of positions
- `null_count`: Counter for consecutive null detections

**Algorithms**:
- **Smoothing**: Moving average over last `smoothing_window` positions (default 5)
  ```python
  smoothed = (sum(x for x, y in recent) / n, sum(y for x, y in recent) / n)
  ```
- **Velocity Calculation**: Linear regression over last 5 positions, or simple delta if <5 positions
  ```python
  velocity = ((x[-1] - x[0]) / len(positions), (y[-1] - y[0]) / len(positions))
  ```
- **Auto-clear**: If `null_count >= 10`, call `clear()`

### Impact Detector

**Responsibility**: Determine when ball has landed and stopped moving

**Interface**:
```python
class ImpactDetector:
    def __init__(self, velocity_threshold: float = 5.0, 
                 confirmation_frames: int = 15,
                 position_tolerance: float = 10.0,
                 debounce_seconds: float = 2.0)
    def check_impact(self, position: Optional[Tuple[float, float]], 
                     velocity: Optional[Tuple[float, float]]) -> Optional[Tuple[float, float]]
    def reset(self) -> None
```

**Key Methods**:
- `check_impact(position, velocity)`: Returns impact position if confirmed, else None
- `reset()`: Clears state (useful for testing)

**State Machine**:
```
IDLE → (velocity < threshold) → MONITORING
MONITORING → (15 frames stable) → CONFIRMED → (publish event) → DEBOUNCE
MONITORING → (position moves >10px) → IDLE
DEBOUNCE → (2 seconds elapsed) → IDLE
```

**State Variables**:
- `state`: Enum {IDLE, MONITORING, DEBOUNCE}
- `candidate_position`: Position being monitored
- `stable_frame_count`: Counter for confirmation
- `last_impact_time`: Timestamp for debounce

**Algorithm**:
1. If in DEBOUNCE state and time elapsed < 2s: return None
2. If in DEBOUNCE state and time elapsed >= 2s: transition to IDLE
3. If velocity magnitude < 5 px/s: transition to MONITORING, record candidate_position
4. If in MONITORING:
   - Check distance from candidate_position
   - If distance > 10px: reset to IDLE
   - If distance <= 10px: increment stable_frame_count
   - If stable_frame_count >= 15: return candidate_position, transition to DEBOUNCE

### Calibration Module

**Responsibility**: Transform camera coordinates to projected surface coordinates using homography

**Interface**:
```python
class CalibrationModule:
    def __init__(self)
    def calibrate(self, camera_points: List[Tuple[int, int]], 
                  surface_points: List[Tuple[int, int]]) -> bool
    def transform_point(self, camera_point: Tuple[float, float]) -> Tuple[float, float]
    def load_homography(self, matrix: np.ndarray) -> None
    def get_homography(self) -> Optional[np.ndarray]
    def is_calibrated(self) -> bool
```

**Key Methods**:
- `calibrate(camera_points, surface_points)`: Computes homography from 4 point correspondences
- `transform_point(camera_point)`: Applies homography transformation to single point
- `load_homography(matrix)`: Loads pre-computed homography matrix
- `get_homography()`: Returns current homography matrix for persistence

**Algorithm**:
- Uses OpenCV `cv2.findHomography(src_points, dst_points, method=0)` for calibration
- Point transformation: `cv2.perspectiveTransform(points, homography_matrix)`
- Requires exactly 4 point correspondences (corners of projected surface)
- Homography is a 3×3 matrix representing perspective transformation

**Performance Target**: <2ms per point transformation

**Calibration Workflow**:
1. Display calibration UI showing 4 corner markers on projected surface
2. User clicks each corner in camera view
3. System records camera coordinates for each corner
4. System knows projected surface coordinates (e.g., [0,0], [1920,0], [1920,1080], [0,1080])
5. Compute homography matrix
6. Save to configuration file

### Grid Mapper

**Responsibility**: Map impact coordinates to 3×3 grid cell indices

**Interface**:
```python
class GridMapper:
    def __init__(self, surface_width: int, surface_height: int, 
                 margin: float = 0.0)
    def map_to_cell(self, position: Tuple[float, float]) -> Optional[int]
    def get_cell_bounds(self, cell_index: int) -> Tuple[float, float, float, float]
```

**Key Methods**:
- `map_to_cell(position)`: Returns grid index 0-8, or None if outside bounds
- `get_cell_bounds(cell_index)`: Returns (x_min, y_min, x_max, y_max) for visualization

**Grid Layout**:
```
0 | 1 | 2
---------
3 | 4 | 5
---------
6 | 7 | 8
```

**Algorithm**:
```python
cell_width = surface_width / 3
cell_height = surface_height / 3

col = int(x / cell_width)
row = int(y / cell_height)

if 0 <= col < 3 and 0 <= row < 3:
    return row * 3 + col
else:
    return None
```

**Margin Handling**: If margin > 0, shrink each cell boundary by margin pixels to create tolerance zones

**Performance Target**: <1ms per mapping

### Game Interface

**Responsibility**: Publish impact events to external game logic

**Interface**:
```python
class GameInterface:
    def __init__(self, log_file: str)
    def register_callback(self, callback: Callable[[int, float], None]) -> None
    def publish_event(self, grid_index: int) -> None
    def get_last_event(self) -> Optional[Tuple[int, float]]
```

**Key Methods**:
- `register_callback(callback)`: Registers function to be called on impact events
- `publish_event(grid_index)`: Logs event, invokes callback, stores as last event
- `get_last_event()`: Returns (grid_index, timestamp) of most recent event

**Event Structure**:
```python
@dataclass
class ImpactEvent:
    grid_index: int
    timestamp: float
    camera_position: Tuple[float, float]
    surface_position: Tuple[float, float]
```

**Logging Format** (JSON Lines):
```json
{"grid_index": 4, "timestamp": 1234567890.123, "camera_pos": [320, 240], "surface_pos": [960, 540]}
```

**Performance Target**: <5ms for event publication

### Configuration Manager

**Responsibility**: Load and save system parameters to JSON file

**Interface**:
```python
class ConfigurationManager:
    def __init__(self, config_path: str = "ball_tracker_config.json")
    def load(self) -> Dict[str, Any]
    def save(self, config: Dict[str, Any]) -> None
    def get(self, key: str, default: Any = None) -> Any
    def set(self, key: str, value: Any) -> None
```

**Configuration Schema**:
```json
{
  "camera": {
    "index": 0,
    "resolution": [640, 480],
    "fps": 30
  },
  "detection": {
    "hsv_lower": [20, 100, 100],
    "hsv_upper": [30, 255, 255],
    "min_contour_area": 100
  },
  "tracking": {
    "history_size": 30,
    "smoothing_window": 5
  },
  "impact": {
    "velocity_threshold": 5.0,
    "confirmation_frames": 15,
    "position_tolerance": 10.0,
    "debounce_seconds": 2.0
  },
  "calibration": {
    "homography_matrix": [[...], [...], [...]],
    "surface_width": 1920,
    "surface_height": 1080
  },
  "grid": {
    "margin": 0.0
  },
  "performance": {
    "max_latency_ms": 50,
    "cpu_warning_threshold": 0.8
  },
  "debug": {
    "enabled": false,
    "show_trajectory": true,
    "show_grid": true,
    "show_fps": true
  }
}
```

**Default Handling**: If config file missing, create with placeholder values (homography_matrix: null, requires calibration)

### Debug Visualizer

**Responsibility**: Render visual overlays for development and troubleshooting

**Interface**:
```python
class DebugVisualizer:
    def __init__(self, enabled: bool)
    def render(self, frame: np.ndarray, 
               centroid: Optional[Tuple[int, int]],
               trajectory: List[Tuple[int, int]],
               grid_bounds: List[Tuple[float, float, float, float]],
               fps: float,
               last_impact: Optional[int]) -> np.ndarray
```

**Visualization Elements**:
- **Ball Centroid**: Green circle (radius 10px) at detected position
- **Trajectory**: Blue polyline connecting last 30 positions
- **Grid Lines**: White lines dividing 3×3 grid
- **Impact Highlight**: Red filled rectangle on impacted cell (1 second duration)
- **FPS Counter**: Text overlay in top-left corner
- **Status Text**: Current state (IDLE, MONITORING, DEBOUNCE)

**Performance**: Rendering happens in separate thread to avoid blocking main pipeline

## Data Models

### Core Data Structures

**Position**:
```python
Position = Tuple[float, float]  # (x, y) coordinates
```

**Trajectory**:
```python
Trajectory = collections.deque[Position]  # Fixed-size circular buffer
```

**Velocity**:
```python
Velocity = Tuple[float, float]  # (vx, vy) in pixels per frame
```

**ImpactEvent**:
```python
@dataclass
class ImpactEvent:
    grid_index: int  # 0-8
    timestamp: float  # Unix timestamp
    camera_position: Position
    surface_position: Position
```

**DetectionResult**:
```python
@dataclass
class DetectionResult:
    centroid: Optional[Position]
    contour_area: float
    processing_time_ms: float
```

**SystemState**:
```python
@dataclass
class SystemState:
    is_running: bool
    fps: float
    frame_count: int
    detection_rate: float  # Percentage of frames with successful detection
    last_error: Optional[str]
    impact_count: int
```

### Configuration Data Model

The configuration is stored as a nested dictionary matching the JSON schema shown in the Configuration Manager section. Type hints:

```python
CameraConfig = TypedDict('CameraConfig', {
    'index': int,
    'resolution': Tuple[int, int],
    'fps': int
})

DetectionConfig = TypedDict('DetectionConfig', {
    'hsv_lower': List[int],
    'hsv_upper': List[int],
    'min_contour_area': int
})

# ... similar for other config sections

SystemConfig = TypedDict('SystemConfig', {
    'camera': CameraConfig,
    'detection': DetectionConfig,
    'tracking': TrackingConfig,
    'impact': ImpactConfig,
    'calibration': CalibrationConfig,
    'grid': GridConfig,
    'performance': PerformanceConfig,
    'debug': DebugConfig
})
```

### State Machine States

**ImpactDetectorState**:
```python
class ImpactState(Enum):
    IDLE = "idle"
    MONITORING = "monitoring"
    DEBOUNCE = "debounce"
```

**CameraState**:
```python
class CameraState(Enum):
    UNINITIALIZED = "uninitialized"
    RUNNING = "running"
    ERROR = "error"
    RECONNECTING = "reconnecting"
```

