# Design Document: Enhanced Analytics Dashboard System

## Overview

The Enhanced Analytics Dashboard System builds on the existing proof-of-concept session logging infrastructure to provide comprehensive, research-backed analytics for early childhood education. The system implements three distinct dashboard layers: Teacher Dashboard (4-tier analytics for classroom management), Student Dashboard (child-friendly progress visualization), and Analytics Engine (backend computation of predictive signals). All dashboards leverage the existing module_extras JSON field from session logs to extract module-specific insights (emotion confusion matrices, clue dependency scores, wrong-bin patterns) and render them as PNG images saved to student-specific folders.

## Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        SL[SessionLogger<br/>session_logger.py]
        SS[Session Files<br/>data/sessions/*.json]
        MS[Module Extras<br/>JSON field]
    end
    
    subgraph "Analytics Layer"
        SA[SessionAnalytics<br/>session_analytics.py]
        AE[Analytics Engine<br/>NEW: analytics_engine.py]
        PC[Predictive Compute<br/>Rolling models]
    end
    
    subgraph "Visualization Layer"
        TD[Teacher Dashboard<br/>NEW: teacher_dashboard.py]
        SD[Student Dashboard<br/>NEW: student_dashboard.py]
        ED[Existing Dashboards<br/>velocity, milestone, difficulty]
    end
    
    subgraph "Output"
        PNG[PNG Reports<br/>data/reports/{student}/]
    end
    
    SL --> SS
    SS --> SA
    SS --> AE
    SA --> TD
    SA --> SD
    AE --> TD
    AE --> PC
    TD --> PNG
    SD --> PNG
    ED --> PNG
    
    MS -.->|emotion_confusion<br/>clue_dependency<br/>wrong_bins| SA
```

## Main Workflow Sequence

```mermaid
sequenceDiagram
    participant User as Teacher/Student
    participant Main as main.py
    participant DG as DashboardGenerator
    participant AE as AnalyticsEngine
    participant SA as SessionAnalytics
    participant TD as TeacherDashboard
    participant SD as StudentDashboard
    participant FS as FileSystem
    
    User->>Main: Click "Dashboard" button
    Main->>DG: generate_all_dashboards(child_id)
    
    DG->>AE: compute_predictive_signals(child_id)
    AE->>SA: get_complete_dashboard_data(child_id)
    SA-->>AE: {engagement, accuracy, speed, pattern}
    AE->>AE: compute_rolling_accuracy_model()
    AE->>AE: compute_engagement_dropoff()
    AE->>AE: compute_adaptive_difficulty_signal()
    AE-->>DG: predictive_signals
    
    DG->>TD: generate_teacher_dashboard(child_id, signals)
    TD->>TD: render_class_overview()
    TD->>TD: render_module_performance()
    TD->>TD: render_module_specific_signals()
    TD->>TD: render_per_student_breakdown()
    TD->>FS: save PNG to data/reports/{student}/
    TD-->>DG: teacher_dashboard.png
    
    DG->>SD: generate_student_dashboard(child_id, signals)
    SD->>SD: render_progress_rewards()
    SD->>SD: render_per_module_mini_stats()
    SD->>FS: save PNG to data/reports/{student}/
    SD-->>DG: student_dashboard.png
    
    DG-->>Main: dashboard_paths
    Main->>User: Open folder with reports
```

## Components and Interfaces

### Component 1: AnalyticsEngine

**Purpose**: Compute predictive signals and advanced metrics from session data

**Interface**:
```python
class AnalyticsEngine:
    def __init__(self, sessions_dir: Optional[str] = None):
        """Initialize with session data source."""
        pass
    
    def compute_predictive_signals(self, child_id: str) -> PredictiveSignals:
        """Compute all predictive signals for a child."""
        pass
    
    def compute_rolling_accuracy_model(self, child_id: str, window: int = 5) -> Dict[str, Any]:
        """Predict next session accuracy using rolling 5-session model."""
        pass
    
    def compute_engagement_dropoff(self, child_id: str) -> Dict[str, float]:
        """Calculate sessions started vs completed per module."""
        pass
    
    def compute_adaptive_difficulty_signal(self, child_id: str, window: int = 3) -> Dict[str, str]:
        """Determine if difficulty should be adjusted based on 3-session window."""
        pass
    
    def compute_class_aggregates(self, child_ids: List[str]) -> ClassAggregates:
        """Aggregate metrics across multiple students for teacher dashboard."""
        pass
```

**Responsibilities**:
- Compute rolling accuracy predictions (5-session window)
- Calculate engagement drop-off rates per module
- Generate adaptive difficulty signals (3-session window)
- Aggregate class-level statistics for teacher view
- Identify at-risk students (accuracy <60%)


### Component 2: TeacherDashboard

**Purpose**: Generate comprehensive 4-tier teacher dashboard as PNG image

**Interface**:
```python
class TeacherDashboard:
    def __init__(self, analytics: SessionAnalytics, engine: AnalyticsEngine):
        """Initialize with analytics and engine instances."""
        pass
    
    def generate(self, child_id: str, save_path: Optional[str] = None) -> str:
        """Generate complete teacher dashboard PNG."""
        pass
    
    def render_class_overview(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 1: Class Overview (4 metrics)."""
        pass
    
    def render_module_performance(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 2: Module Performance (heatmap + time-to-answer)."""
        pass
    
    def render_module_specific_signals(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 3: Module-Specific Signals (confusion matrix, clue dependency, wrong-bin map)."""
        pass
    
    def render_per_student_breakdown(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 4: Per-Student Breakdown (progress table + sparklines + anomaly flags)."""
        pass
```

**Responsibilities**:
- Render 4-tier teacher dashboard layout
- Use color coding (Green = Good, Red = Needs Help)
- Display module-specific signals (emotion confusion, clue dependency, wrong-bin patterns)
- Show per-student breakdown with 7-day sparklines
- Flag anomalies (accuracy drop >20% vs rolling avg)
- Save as PNG to data/reports/{student_name}/teacher_dashboard.png


### Component 3: StudentDashboard

**Purpose**: Generate child-friendly student dashboard as PNG image

**Interface**:
```python
class StudentDashboard:
    def __init__(self, analytics: SessionAnalytics, engine: AnalyticsEngine):
        """Initialize with analytics and engine instances."""
        pass
    
    def generate(self, child_id: str, save_path: Optional[str] = None) -> str:
        """Generate complete student dashboard PNG."""
        pass
    
    def render_progress_rewards(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render progress & rewards section (XP, badges, streak, questions answered)."""
        pass
    
    def render_per_module_mini_stats(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render per-module mini stats (star rating, sessions, recommended next)."""
        pass
    
    def calculate_xp_and_level(self, child_id: str) -> Tuple[int, int]:
        """Calculate XP earned and current level."""
        pass
    
    def get_badges_earned(self, child_id: str) -> List[Dict[str, Any]]:
        """Get list of badges earned (streak, accuracy, speed)."""
        pass
    
    def recommend_next_module(self, child_id: str) -> Tuple[str, str]:
        """AI-suggested next module with reason."""
        pass
```

**Responsibilities**:
- Render child-friendly dashboard with XP, badges, stars
- Display progress bars and streak counters
- Show per-module star ratings (1-3 stars from accuracy)
- Recommend next module with AI-generated reason
- Use bright colors and emoji/icons for engagement
- Save as PNG to data/reports/{student_name}/student_dashboard.png


### Component 4: DashboardGenerator

**Purpose**: Orchestrate generation of all dashboard types

**Interface**:
```python
class DashboardGenerator:
    def __init__(self):
        """Initialize with analytics, engine, and dashboard instances."""
        pass
    
    def generate_all_dashboards(self, child_id: str) -> Dict[str, str]:
        """Generate all dashboards for a child and return file paths."""
        pass
    
    def generate_teacher_dashboard(self, child_id: str) -> str:
        """Generate teacher dashboard only."""
        pass
    
    def generate_student_dashboard(self, child_id: str) -> str:
        """Generate student dashboard only."""
        pass
    
    def generate_existing_dashboards(self, child_id: str) -> Dict[str, str]:
        """Generate existing dashboards (velocity, milestone, difficulty)."""
        pass
    
    def open_reports_folder(self, child_id: str) -> None:
        """Open the student's reports folder in file explorer."""
        pass
```

**Responsibilities**:
- Coordinate generation of all dashboard types
- Ensure consistent folder structure (data/reports/{student_name}/)
- Handle errors gracefully (missing data, computation failures)
- Open reports folder automatically after generation
- Integrate with main.py launcher (Dashboard button)


## Data Models

### Model 1: PredictiveSignals

```python
class PredictiveSignals(TypedDict):
    """Predictive signals computed by AnalyticsEngine."""
    predicted_accuracy: Dict[str, Any]  # {"next_session": 0.75, "confidence": 0.85, "risk_level": "low"}
    engagement_dropoff: Dict[str, float]  # {"ball_tracking": 0.1, "empathy_training": 0.3}
    adaptive_difficulty_signal: Dict[str, str]  # {"ball_tracking": "upgrade", "reading": "maintain"}
    at_risk_flag: bool  # True if accuracy <60% in last 5 sessions
    anomaly_detected: bool  # True if accuracy drop >20% vs rolling avg
```

**Validation Rules**:
- predicted_accuracy.next_session must be between 0.0 and 1.0
- risk_level must be one of: "low", "medium", "high"
- engagement_dropoff values must be between 0.0 and 1.0
- adaptive_difficulty_signal values must be one of: "upgrade", "downgrade", "maintain"


### Model 2: ClassAggregates

```python
class ClassAggregates(TypedDict):
    """Aggregated metrics across multiple students."""
    avg_accuracy_per_module: Dict[str, float]  # {"ball_tracking": 0.78, "reading": 0.82}
    avg_accuracy_per_week: List[float]  # [0.75, 0.78, 0.80, 0.82]
    sessions_completed_count: int
    sessions_completed_trend: str  # "increasing", "decreasing", "stable"
    students_at_risk: List[str]  # ["child_001", "child_003"]
    avg_session_duration_vs_target: Dict[str, float]  # {"actual": 4.5, "target": 5.0}
```

**Validation Rules**:
- All accuracy values must be between 0.0 and 1.0
- sessions_completed_trend must be one of: "increasing", "decreasing", "stable"
- avg_session_duration_vs_target.actual and .target must be positive floats


### Model 3: TeacherDashboardData

```python
class TeacherDashboardData(TypedDict):
    """Complete data structure for teacher dashboard rendering."""
    class_overview: Dict[str, Any]
    module_performance: Dict[str, Any]
    module_specific_signals: Dict[str, Any]
    per_student_breakdown: Dict[str, Any]
```

**class_overview structure**:
```python
{
    "avg_accuracy_per_module": {"ball_tracking": 0.78, "reading": 0.82},
    "avg_accuracy_per_week": [0.75, 0.78, 0.80, 0.82],
    "sessions_completed": {"count": 45, "trend": "increasing"},
    "students_at_risk": ["child_001", "child_003"],
    "avg_session_duration": {"actual": 4.5, "target": 5.0}
}
```

**module_performance structure**:
```python
{
    "accuracy_heatmap": {
        "ball_tracking": [0.8, 0.75, 0.82, 0.78],  # per student
        "reading": [0.9, 0.85, 0.88, 0.92]
    },
    "avg_time_to_answer": {
        "ball_tracking": {"child_001": 3.2, "child_002": 2.8},
        "reading": {"child_001": 4.5, "child_002": 3.9}
    },
    "difficulty_reached": {
        "ball_tracking": {"easy": 0.3, "medium": 0.5, "hard": 0.2}
    }
}
```

**module_specific_signals structure**:
```python
{
    "emotion_confusion_matrix": {
        "worried": {"scared": 5, "sad": 2},
        "happy": {"excited": 1}
    },
    "clue_dependency": {
        "avg_clues_per_riddle": 1.8,
        "high_dependency_students": ["child_001"]
    },
    "wrong_bin_map": {
        "apple→vehicles": 3,
        "car→fruits": 2
    }
}
```

**per_student_breakdown structure**:
```python
{
    "students": [
        {
            "name": "Rohan",
            "accuracy": 0.85,
            "streak": 7,
            "weakest_module": "empathy_training",
            "last_active": "2026-04-01",
            "sparkline": [0.75, 0.78, 0.80, 0.82, 0.85, 0.87, 0.85],
            "anomaly_flag": False
        }
    ]
}
```


### Model 4: StudentDashboardData

```python
class StudentDashboardData(TypedDict):
    """Complete data structure for student dashboard rendering."""
    progress_rewards: Dict[str, Any]
    per_module_stats: Dict[str, Any]
```

**progress_rewards structure**:
```python
{
    "xp": {"current": 1250, "level": 5, "next_level_at": 1500, "earned_this_week": 320},
    "badges": [
        {"name": "7-Day Streak", "icon": "🔥", "earned_date": "2026-03-25"},
        {"name": "Accuracy Master", "icon": "🎯", "earned_date": "2026-03-28"},
        {"name": "Speed Demon", "icon": "⚡", "earned_date": "2026-04-01"}
    ],
    "questions_answered": {"correct": 45, "total": 52, "today": 12},
    "best_streak": {"all_time": 15, "today": 7}
}
```

**per_module_stats structure**:
```python
{
    "ball_tracking": {
        "star_rating": 3,  # 1-3 stars from accuracy
        "sessions_played": 12,
        "last_played": "2026-04-01",
        "accuracy": 0.85
    },
    "reading": {
        "star_rating": 2,
        "sessions_played": 8,
        "last_played": "2026-03-30",
        "accuracy": 0.72
    },
    "recommended_next": {
        "module": "empathy_training",
        "reason": "You're doing great! Try this new challenge 🌟"
    }
}
```


## Algorithmic Pseudocode

### Main Processing Algorithm

```pascal
ALGORITHM generate_all_dashboards(child_id)
INPUT: child_id of type String
OUTPUT: dashboard_paths of type Dictionary

BEGIN
  ASSERT child_id is not empty
  
  // Step 1: Initialize components
  analytics ← SessionAnalytics()
  engine ← AnalyticsEngine()
  teacher_dash ← TeacherDashboard(analytics, engine)
  student_dash ← StudentDashboard(analytics, engine)
  
  // Step 2: Compute predictive signals
  signals ← engine.compute_predictive_signals(child_id)
  
  // Step 3: Generate teacher dashboard
  teacher_path ← teacher_dash.generate(child_id)
  
  // Step 4: Generate student dashboard
  student_path ← student_dash.generate(child_id)
  
  // Step 5: Generate existing dashboards
  velocity_path ← plot_velocity_dashboard(child_id)
  milestone_path ← plot_milestone_map(child_id)
  difficulty_path ← plot_difficulty_history(child_id)
  
  // Step 6: Collect all paths
  dashboard_paths ← {
    "teacher": teacher_path,
    "student": student_path,
    "velocity": velocity_path,
    "milestone": milestone_path,
    "difficulty": difficulty_path
  }
  
  ASSERT all paths exist and are valid PNG files
  
  RETURN dashboard_paths
END
```

**Preconditions**:
- child_id exists in the system
- At least one session has been logged for the child
- Session files are valid JSON with required fields

**Postconditions**:
- All dashboard PNG files are created in data/reports/{student_name}/
- dashboard_paths contains valid file paths
- No exceptions are raised (errors handled gracefully)

**Loop Invariants**: N/A (no loops in main algorithm)


### Rolling Accuracy Prediction Algorithm

```pascal
ALGORITHM compute_rolling_accuracy_model(child_id, window)
INPUT: child_id of type String, window of type Integer (default 5)
OUTPUT: prediction of type Dictionary

BEGIN
  ASSERT window > 0
  
  // Step 1: Load recent sessions
  sessions ← get_sessions(child_id)
  ASSERT length(sessions) >= window
  
  // Step 2: Extract accuracy values from last N sessions
  recent_accuracies ← []
  FOR i FROM 0 TO window - 1 DO
    ASSERT sessions[i].accuracy is valid (0.0 to 1.0)
    recent_accuracies.append(sessions[i].accuracy)
  END FOR
  
  // Step 3: Compute linear regression
  x ← [0, 1, 2, ..., window - 1]
  y ← recent_accuracies
  slope, intercept ← linear_regression(x, y)
  
  // Step 4: Predict next session accuracy
  next_x ← window
  predicted_accuracy ← slope * next_x + intercept
  predicted_accuracy ← clamp(predicted_accuracy, 0.0, 1.0)
  
  // Step 5: Calculate confidence (R² score)
  confidence ← compute_r_squared(x, y, slope, intercept)
  
  // Step 6: Determine risk level
  IF predicted_accuracy < 0.6 THEN
    risk_level ← "high"
  ELSE IF predicted_accuracy < 0.75 THEN
    risk_level ← "medium"
  ELSE
    risk_level ← "low"
  END IF
  
  prediction ← {
    "next_session": predicted_accuracy,
    "confidence": confidence,
    "risk_level": risk_level,
    "trend": IF slope > 0 THEN "improving" ELSE "declining"
  }
  
  ASSERT prediction.next_session >= 0.0 AND prediction.next_session <= 1.0
  
  RETURN prediction
END
```

**Preconditions**:
- child_id has at least `window` sessions logged
- All session accuracy values are between 0.0 and 1.0
- window is a positive integer

**Postconditions**:
- predicted_accuracy is clamped between 0.0 and 1.0
- risk_level is one of: "low", "medium", "high"
- confidence is between 0.0 and 1.0

**Loop Invariants**:
- All accuracy values in recent_accuracies are valid (0.0 to 1.0)
- Length of recent_accuracies equals window after loop completion


### Adaptive Difficulty Signal Algorithm

```pascal
ALGORITHM compute_adaptive_difficulty_signal(child_id, window)
INPUT: child_id of type String, window of type Integer (default 3)
OUTPUT: signals of type Dictionary

BEGIN
  ASSERT window > 0
  
  // Step 1: Load recent sessions per module
  sessions ← get_sessions(child_id)
  sessions_by_module ← group_by_module(sessions)
  
  signals ← {}
  
  // Step 2: Process each module
  FOR EACH module IN sessions_by_module DO
    module_sessions ← sessions_by_module[module]
    
    IF length(module_sessions) < window THEN
      signals[module] ← "maintain"  // Not enough data
      CONTINUE
    END IF
    
    // Step 3: Get last N sessions for this module
    recent ← module_sessions[0:window]
    
    // Step 4: Calculate average accuracy
    avg_accuracy ← sum(s.accuracy FOR s IN recent) / window
    
    // Step 5: Calculate consistency (standard deviation)
    std_dev ← standard_deviation([s.accuracy FOR s IN recent])
    
    // Step 6: Determine signal
    IF avg_accuracy >= 0.85 AND std_dev < 0.1 THEN
      signals[module] ← "upgrade"  // Consistently high performance
    ELSE IF avg_accuracy < 0.6 OR std_dev > 0.2 THEN
      signals[module] ← "downgrade"  // Struggling or inconsistent
    ELSE
      signals[module] ← "maintain"  // Appropriate difficulty
    END IF
    
    ASSERT signals[module] IN ["upgrade", "downgrade", "maintain"]
  END FOR
  
  RETURN signals
END
```

**Preconditions**:
- child_id has sessions logged
- window is a positive integer
- All session accuracy values are between 0.0 and 1.0

**Postconditions**:
- All signal values are one of: "upgrade", "downgrade", "maintain"
- Modules with insufficient data default to "maintain"

**Loop Invariants**:
- All processed modules have valid signal values
- avg_accuracy is between 0.0 and 1.0 for each module


### Emotion Confusion Matrix Extraction Algorithm

```pascal
ALGORITHM extract_emotion_confusion_matrix(child_id)
INPUT: child_id of type String
OUTPUT: confusion_matrix of type Dictionary

BEGIN
  // Step 1: Load all empathy training sessions
  sessions ← get_sessions(child_id, module_name="empathy_training")
  
  IF length(sessions) = 0 THEN
    RETURN {}  // No empathy training data
  END IF
  
  // Step 2: Initialize confusion matrix
  confusion_matrix ← {}
  
  // Step 3: Process each session
  FOR EACH session IN sessions DO
    module_extras ← session.module_extras
    emotion_attempts ← module_extras.get("emotion_attempts", [])
    
    // Step 4: Process each emotion attempt
    FOR EACH attempt IN emotion_attempts DO
      shown ← attempt.get("shown", "")
      chosen ← attempt.get("chosen", "")
      
      // Only record mismatches (confusion)
      IF shown != "" AND chosen != "" AND shown != chosen THEN
        IF shown NOT IN confusion_matrix THEN
          confusion_matrix[shown] ← {}
        END IF
        
        IF chosen NOT IN confusion_matrix[shown] THEN
          confusion_matrix[shown][chosen] ← 0
        END IF
        
        confusion_matrix[shown][chosen] ← confusion_matrix[shown][chosen] + 1
      END IF
    END FOR
  END FOR
  
  ASSERT all keys in confusion_matrix are valid emotion names
  ASSERT all values are positive integers
  
  RETURN confusion_matrix
END
```

**Preconditions**:
- child_id exists in the system
- Session files contain valid module_extras with emotion_attempts

**Postconditions**:
- confusion_matrix only contains mismatches (shown != chosen)
- All counts are positive integers
- Empty dictionary returned if no empathy training sessions

**Loop Invariants**:
- All confusion counts are non-negative integers
- Matrix structure remains valid throughout iteration


## Key Functions with Formal Specifications

### Function 1: AnalyticsEngine.compute_predictive_signals()

```python
def compute_predictive_signals(self, child_id: str) -> PredictiveSignals:
    """Compute all predictive signals for a child."""
    pass
```

**Preconditions:**
- child_id is non-empty string
- child_id exists in session data
- At least 5 sessions logged for rolling accuracy model

**Postconditions:**
- Returns valid PredictiveSignals dictionary
- All accuracy predictions are between 0.0 and 1.0
- risk_level is one of: "low", "medium", "high"
- No exceptions raised (errors handled gracefully)

**Loop Invariants:** N/A


### Function 2: TeacherDashboard.generate()

```python
def generate(self, child_id: str, save_path: Optional[str] = None) -> str:
    """Generate complete teacher dashboard PNG."""
    pass
```

**Preconditions:**
- child_id is non-empty string
- child_id exists in session data
- matplotlib is installed and available
- data/reports/ directory exists or can be created

**Postconditions:**
- Returns valid file path to generated PNG
- PNG file exists at returned path
- PNG contains all 4 tiers of teacher dashboard
- File is saved to data/reports/{student_name}/teacher_dashboard.png
- No exceptions raised (errors logged and handled)

**Loop Invariants:** N/A


### Function 3: StudentDashboard.recommend_next_module()

```python
def recommend_next_module(self, child_id: str) -> Tuple[str, str]:
    """AI-suggested next module with reason."""
    pass
```

**Preconditions:**
- child_id is non-empty string
- child_id has at least one session logged
- Module accuracy data is available

**Postconditions:**
- Returns tuple of (module_name, reason)
- module_name is one of the 7 valid modules
- reason is child-friendly string with emoji
- Recommendation is based on weakest module or variety
- No exceptions raised

**Loop Invariants:** N/A


### Function 4: DashboardGenerator.generate_all_dashboards()

```python
def generate_all_dashboards(self, child_id: str) -> Dict[str, str]:
    """Generate all dashboards for a child and return file paths."""
    pass
```

**Preconditions:**
- child_id is non-empty string
- child_id exists in session data
- All dashboard components are initialized
- File system has write permissions

**Postconditions:**
- Returns dictionary with keys: "teacher", "student", "velocity", "milestone", "difficulty"
- All returned paths are valid PNG files
- All files exist in data/reports/{student_name}/ directory
- Reports folder is opened automatically
- Errors are logged but do not crash the system

**Loop Invariants:** N/A


## Example Usage

### Example 1: Generate All Dashboards from Main Launcher

```python
# In main.py, when user clicks "Dashboard" button
from analytics.dashboard_generator import DashboardGenerator

generator = DashboardGenerator()
dashboard_paths = generator.generate_all_dashboards(child_id="e287d0ac")

# Output:
# {
#   "teacher": "data/reports/Rohan/teacher_dashboard.png",
#   "student": "data/reports/Rohan/student_dashboard.png",
#   "velocity": "data/reports/Rohan/Rohan_Progress.png",
#   "milestone": "data/reports/Rohan/Rohan_Achievements.png",
#   "difficulty": "data/reports/Rohan/Rohan_Challenge_Levels.png"
# }

# Folder automatically opens with all reports
```

### Example 2: Generate Teacher Dashboard Only

```python
from analytics.teacher_dashboard import TeacherDashboard
from analytics.session_analytics import SessionAnalytics
from analytics.analytics_engine import AnalyticsEngine

analytics = SessionAnalytics()
engine = AnalyticsEngine()
teacher_dash = TeacherDashboard(analytics, engine)

path = teacher_dash.generate(child_id="e287d0ac")
print(f"Teacher dashboard saved to: {path}")
```

### Example 3: Compute Predictive Signals

```python
from analytics.analytics_engine import AnalyticsEngine

engine = AnalyticsEngine()
signals = engine.compute_predictive_signals(child_id="e287d0ac")

print(f"Predicted next session accuracy: {signals['predicted_accuracy']['next_session']:.2%}")
print(f"Risk level: {signals['predicted_accuracy']['risk_level']}")
print(f"At-risk flag: {signals['at_risk_flag']}")

# Output:
# Predicted next session accuracy: 78.50%
# Risk level: medium
# At-risk flag: False
```

### Example 4: Get Module-Specific Signals

```python
from analytics.session_analytics import SessionAnalytics

analytics = SessionAnalytics()
pattern_metrics = analytics.get_pattern_metrics(child_id="e287d0ac")

# Emotion confusion matrix (Empathy Training)
print("Emotion confusion:")
for shown, confused_with in pattern_metrics["emotion_confusion_matrix"].items():
    for chosen, count in confused_with.items():
        print(f"  {shown} → {chosen}: {count} times")

# Clue dependency (Who's That)
print(f"\nClue dependency score: {pattern_metrics['clue_dependency_score']:.2f}")

# Wrong bin patterns (Grab & Sort)
print("\nWrong bin patterns:")
for error, count in pattern_metrics["wrong_category_pattern"].items():
    print(f"  {error}: {count} times")
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Accuracy Bounds

For any child_id and any prediction computed by the analytics engine, the predicted accuracy for the next session must be a valid probability between 0.0 and 1.0.

**Validates: Requirements 2.4, 26.4**

### Property 2: Risk Level Validity

For any child_id and any predictive signals computed, the risk level must be one of the three valid categories: "low", "medium", or "high".

**Validates: Requirements 2.5, 2.6, 2.7**

### Property 3: Dashboard File Existence

For any child_id and any dashboard generated, all returned file paths must point to existing, valid PNG files.

**Validates: Requirements 17.5, 11.7, 12.9**

### Property 4: Adaptive Difficulty Signal Validity

For any child_id, any module, and any adaptive difficulty signal computed, the signal must be one of three valid actions: "upgrade", "downgrade", or "maintain".

**Validates: Requirements 3.3, 3.4, 3.5**

### Property 5: Emotion Confusion Matrix Structure

For any child_id and any emotion confusion matrix extracted, all entries must represent mismatches (shown emotion differs from chosen emotion) with positive counts.

**Validates: Requirements 8.2, 8.3**

### Property 6: Student Name Folder Consistency

For any child_id and any dashboard type, all dashboard files must be saved in the student's name-based folder following the pattern: data/reports/{student_name}/{filename}.png

**Validates: Requirements 18.1, 18.4**

### Property 7: XP and Level Calculation

For any child_id, the XP must be non-negative, level must start at 1, and level must equal floor(XP / 300) + 1.

**Validates: Requirements 13.1, 13.2, 13.3, 13.4**

### Property 8: Level Monotonicity

For any child_id, when XP increases, the level must never decrease.

**Validates: Requirement 13.5**

### Property 9: Star Rating Bounds

For any child_id and any module, the star rating must be between 1 and 3 stars inclusive.

**Validates: Requirements 15.1, 15.2, 15.3, 15.4**

### Property 10: Engagement Dropoff Bounds

For any child_id and any module, the engagement dropoff rate must be a valid probability between 0.0 and 1.0.

**Validates: Requirements 4.2**

### Property 11: Anomaly Detection Threshold

For any child_id and any predictive signals computed, the anomaly_detected flag is set to true if and only if current accuracy drops more than 20% below the rolling average.

**Validates: Requirement 6.1**

### Property 12: Rolling Window Size

For any child_id, when computing rolling accuracy prediction, the system must use exactly the last 5 sessions (or fewer if insufficient data exists).

**Validates: Requirement 2.1**

### Property 13: Adaptive Difficulty Window Size

For any child_id and any module, when computing adaptive difficulty signals, the system must use exactly the last 3 sessions per module (or return "maintain" if insufficient data).

**Validates: Requirements 3.1, 3.2**

### Property 14: Module Independence

For any child_id, changing sessions for one module must not affect the adaptive difficulty signal or engagement dropoff for any other module.

**Validates: Requirements 3.6, 4.4**

### Property 15: At-Risk Threshold

For any child_id with at least 5 sessions, the at_risk_flag is set to true if and only if average accuracy in the last 5 sessions is below 0.6.

**Validates: Requirement 5.1**

### Property 16: Badge Uniqueness

For any child_id, each badge type can only be awarded once, regardless of how many times the criteria are met.

**Validates: Requirement 14.5**

### Property 17: Module Recommendation Validity

For any child_id, the recommended next module must be one of the 7 valid modules in the system.

**Validates: Requirement 16.4**

### Property 18: Path Sanitization

For any student name containing special characters, the file system path must have those characters removed or replaced to create a valid directory name.

**Validates: Requirements 18.2, 25.3**

### Property 19: Security Path Validation

For any file path used in dashboard generation, the path must be validated to prevent directory traversal attacks and must be restricted to the data/reports/ directory.

**Validates: Requirements 25.5, 25.6**

### Property 20: Error Resilience

For any child_id, if any individual dashboard generation fails, the system must continue generating remaining dashboards without crashing.

**Validates: Requirements 17.7, 11.8, 21.4**


## Error Handling

### Error Scenario 1: Insufficient Session Data

**Condition**: Child has fewer than 5 sessions (minimum for rolling accuracy model)

**Response**: 
- Rolling accuracy prediction returns default values: {"next_session": 0.5, "confidence": 0.0, "risk_level": "unknown"}
- Dashboard displays "Not enough data yet" message
- Other metrics computed with available data

**Recovery**: System continues to generate dashboards with partial data

### Error Scenario 2: Missing module_extras Field

**Condition**: Session file lacks module_extras or has invalid structure

**Response**:
- Module-specific signals return empty dictionaries
- Emotion confusion matrix, clue dependency, wrong-bin map show "No data"
- Core metrics (accuracy, duration, score) still displayed

**Recovery**: System logs warning and continues with available data

### Error Scenario 3: File System Write Failure

**Condition**: Cannot write PNG file to data/reports/ directory

**Response**:
- Error logged with full traceback
- User shown error message: "Failed to generate dashboard: [reason]"
- Attempt to save to temporary directory as fallback

**Recovery**: System does not crash; user can retry or check permissions

### Error Scenario 4: Invalid Child ID

**Condition**: child_id does not exist in session data

**Response**:
- generate_all_dashboards() returns empty dictionary
- Error message: "No session data found for child: {child_id}"
- Suggestion to play at least one game session

**Recovery**: System returns gracefully without generating files

### Error Scenario 5: Matplotlib Import Failure

**Condition**: matplotlib not installed or import fails

**Response**:
- Error message: "Dashboard generation requires matplotlib. Install with: pip install matplotlib"
- System logs error and returns None
- Main launcher shows user-friendly error dialog

**Recovery**: User installs matplotlib and retries


## Testing Strategy

### Unit Testing Approach

**Test Coverage Goals**: 80% code coverage for all analytics and dashboard components

**Key Test Cases**:

1. **AnalyticsEngine Tests**:
   - Test rolling accuracy prediction with 5, 10, 20 sessions
   - Test edge case: all sessions have same accuracy (flat line)
   - Test edge case: accuracy alternates between 0 and 1 (high variance)
   - Test adaptive difficulty signal with consistent high/low performance
   - Test engagement dropoff calculation with various session patterns

2. **TeacherDashboard Tests**:
   - Test dashboard generation with minimal data (1 session)
   - Test dashboard generation with full data (50+ sessions)
   - Test emotion confusion matrix rendering with empty/full data
   - Test per-student breakdown with 1, 5, 20 students
   - Test color coding (green for good, red for needs help)

3. **StudentDashboard Tests**:
   - Test XP and level calculation (0 XP, 300 XP, 1500 XP)
   - Test badge earning logic (streak, accuracy, speed)
   - Test star rating calculation (accuracy 0.3, 0.6, 0.9)
   - Test module recommendation logic (weakest module, variety)
   - Test child-friendly text generation

4. **DashboardGenerator Tests**:
   - Test generate_all_dashboards() with valid child_id
   - Test error handling for invalid child_id
   - Test folder creation and file naming
   - Test integration with existing dashboards (velocity, milestone, difficulty)


### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python)

**Property Tests**:

1. **Accuracy Prediction Bounds**:
   - Property: All predicted accuracies are between 0.0 and 1.0
   - Strategy: Generate random session histories with varying accuracy patterns
   - Invariant: `0.0 <= predicted_accuracy <= 1.0` for all inputs

2. **Risk Level Consistency**:
   - Property: Risk level matches predicted accuracy thresholds
   - Strategy: Generate sessions with controlled accuracy values
   - Invariant: `accuracy < 0.6 => risk_level == "high"`

3. **Dashboard File Generation**:
   - Property: All generated files exist and are valid PNGs
   - Strategy: Generate dashboards for random child_ids with varying data
   - Invariant: `file_exists(path) and is_valid_png(path)` for all outputs

4. **Emotion Confusion Matrix Structure**:
   - Property: Matrix only contains mismatches with positive counts
   - Strategy: Generate random emotion attempt sequences
   - Invariant: `shown != chosen and count > 0` for all matrix entries

5. **XP and Level Calculation**:
   - Property: Level increases monotonically with XP
   - Strategy: Generate random XP values from 0 to 10000
   - Invariant: `xp1 < xp2 => level(xp1) <= level(xp2)`


### Integration Testing Approach

**Integration Test Scenarios**:

1. **End-to-End Dashboard Generation**:
   - Create test child with 20 sessions across all 7 modules
   - Generate all dashboards via DashboardGenerator
   - Verify all 5 PNG files are created
   - Verify folder structure matches expected pattern
   - Verify file sizes are reasonable (>10KB, <5MB)

2. **Module-Specific Signal Extraction**:
   - Create test sessions with module_extras for all 7 modules
   - Extract emotion confusion matrix from empathy_training sessions
   - Extract clue dependency from whos_that sessions
   - Extract wrong-bin patterns from grab_sort sessions
   - Verify all signals are correctly computed and displayed

3. **Predictive Signal Integration**:
   - Create test child with declining accuracy trend
   - Compute predictive signals
   - Verify at-risk flag is set
   - Verify adaptive difficulty signal suggests downgrade
   - Verify teacher dashboard highlights student in red

4. **Main Launcher Integration**:
   - Launch main.py
   - Select test child
   - Click "Dashboard" button
   - Verify all dashboards generate without errors
   - Verify reports folder opens automatically
   - Verify no pygame/matplotlib conflicts


## Performance Considerations

### Computation Performance

**Challenge**: Computing predictive signals for 20+ students with 50+ sessions each

**Optimization Strategies**:
- Cache session data in memory after first load (avoid repeated file I/O)
- Use numpy for vectorized accuracy calculations (10x faster than loops)
- Compute class aggregates in parallel using multiprocessing
- Lazy load module_extras only when needed for module-specific signals

**Target Performance**:
- Single student dashboard generation: <2 seconds
- Class-wide dashboard (20 students): <10 seconds
- Rolling accuracy prediction: <100ms per student

### Rendering Performance

**Challenge**: Matplotlib rendering can be slow for complex dashboards

**Optimization Strategies**:
- Use Agg backend (non-interactive, faster rendering)
- Reuse figure objects instead of creating new ones
- Limit sparkline resolution to 30 points max
- Use lower DPI (150) for faster rendering without quality loss

**Target Performance**:
- Teacher dashboard rendering: <3 seconds
- Student dashboard rendering: <2 seconds
- All 5 dashboards: <10 seconds total

### Memory Considerations

**Challenge**: Loading all session files into memory for large datasets

**Optimization Strategies**:
- Stream session files instead of loading all at once
- Use generators for session iteration
- Clear matplotlib figures after saving to free memory
- Limit session history to last 100 sessions per child

**Target Memory Usage**:
- Peak memory: <500MB for 20 students with 100 sessions each
- Memory leak prevention: Explicit figure cleanup after each render


## Security Considerations

### Data Privacy

**Concern**: Student session data contains sensitive information (names, performance metrics)

**Mitigation Strategies**:
- Store all session files locally (no cloud upload)
- Use child_id (UUID) as primary identifier in session files
- Sanitize student names in file paths (remove special characters)
- Do not include personally identifiable information in error logs
- Provide option to anonymize dashboards for sharing (replace names with "Student A", "Student B")

### File System Security

**Concern**: Dashboard generation writes files to disk

**Mitigation Strategies**:
- Validate all file paths to prevent directory traversal attacks
- Use os.path.join() for safe path construction
- Restrict write access to data/reports/ directory only
- Validate child_id format (UUID or alphanumeric) before file operations
- Set appropriate file permissions (read/write for owner only)

### Input Validation

**Concern**: Malicious or malformed session data could crash the system

**Mitigation Strategies**:
- Validate all session JSON files against schema before processing
- Use try-except blocks around all file I/O operations
- Sanitize all user inputs (child_id, module_name) before use
- Limit session file size to prevent memory exhaustion
- Validate accuracy values are between 0.0 and 1.0

### Teacher Authentication

**Concern**: Students should not access teacher dashboards

**Mitigation Strategies**:
- Integrate with existing teacher_auth.py for access control
- Require teacher password before generating teacher dashboards
- Student dashboards are always accessible (child-friendly)
- Log all dashboard generation attempts for audit trail


## Dependencies

### Python Libraries

**Core Dependencies** (already in project):
- `matplotlib>=3.5.0` - Dashboard rendering and visualization
- `numpy>=1.21.0` - Numerical computations and vectorized operations
- `json` (stdlib) - Session data parsing
- `os` (stdlib) - File system operations
- `datetime` (stdlib) - Date/time handling

**New Dependencies** (to be added):
- `scipy>=1.7.0` - Linear regression for rolling accuracy prediction
- `pandas>=1.3.0` (optional) - Data manipulation for class aggregates

### Existing Project Components

**Direct Dependencies**:
- `core/session_logger.py` - Session data loading
- `core/session_schema.py` - Module extras validation
- `analytics/session_analytics.py` - Base analytics extraction
- `analytics/velocity_dashboard.py` - Existing dashboard (integration)
- `analytics/milestone_map.py` - Existing dashboard (integration)
- `analytics/difficulty_chart.py` - Existing dashboard (integration)
- `core/child_profile.py` - Child name lookup

**Indirect Dependencies**:
- `core/milestone_registry.py` - Badge/achievement data
- `core/difficulty_engine.py` - Difficulty level t