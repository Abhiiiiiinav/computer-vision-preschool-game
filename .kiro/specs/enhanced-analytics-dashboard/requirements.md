# Requirements Document: Enhanced Analytics Dashboard System

## Introduction

The Enhanced Analytics Dashboard System provides comprehensive, research-backed analytics for early childhood education by building on existing session logging infrastructure. The system delivers three dashboard layers: Teacher Dashboard (4-tier analytics for classroom management), Student Dashboard (child-friendly progress visualization), and Analytics Engine (predictive signals computation). All dashboards leverage the module_extras JSON field from session logs and render as PNG images saved to student-specific folders.

## Glossary

- **Analytics_Engine**: Backend computation component that processes session data to generate predictive signals and advanced metrics
- **Teacher_Dashboard**: Comprehensive 4-tier visualization system for educators showing class overview, module performance, module-specific signals, and per-student breakdown
- **Student_Dashboard**: Child-friendly visualization showing progress, rewards, XP, badges, and per-module statistics
- **Dashboard_Generator**: Orchestration component that coordinates generation of all dashboard types
- **Session_Analytics**: Existing component that extracts base analytics from session log files
- **Predictive_Signals**: Computed metrics including rolling accuracy predictions, engagement dropoff rates, and adaptive difficulty recommendations
- **Module_Extras**: JSON field in session logs containing module-specific data (emotion confusion matrices, clue dependency scores, wrong-bin patterns)
- **Rolling_Accuracy_Model**: Linear regression model using 5-session window to predict next session accuracy
- **Adaptive_Difficulty_Signal**: Recommendation (upgrade/downgrade/maintain) based on 3-session performance window
- **Engagement_Dropoff**: Ratio of sessions started vs completed per module
- **At_Risk_Flag**: Boolean indicator when student accuracy falls below 60% in last 5 sessions
- **Anomaly_Flag**: Boolean indicator when accuracy drops more than 20% vs rolling average
- **XP_System**: Experience points system where students earn XP for correct answers and level up every 300 XP
- **Star_Rating**: 1-3 star rating per module based on accuracy thresholds
- **Confusion_Matrix**: Map of emotion mismatches in empathy training (shown emotion → chosen emotion → count)
- **Clue_Dependency**: Average number of clues needed per riddle in Who's That module
- **Wrong_Bin_Pattern**: Map of incorrect categorizations in Grab & Sort module

## Requirements

### Requirement 1: Analytics Engine Initialization

**User Story:** As a system administrator, I want the analytics engine to initialize with session data, so that predictive signals can be computed for all students.

#### Acceptance Criteria

1. WHEN the Analytics_Engine is initialized, THE System SHALL load session data from the configured sessions directory
2. WHERE no sessions directory is specified, THE Analytics_Engine SHALL default to "data/sessions/"
3. WHEN session files are loaded, THE System SHALL validate JSON structure before processing
4. IF a session file is malformed, THEN THE System SHALL log a warning and skip that file
5. WHEN initialization completes, THE Analytics_Engine SHALL be ready to compute predictive signals

### Requirement 2: Rolling Accuracy Prediction

**User Story:** As a teacher, I want to see predicted accuracy for each student's next session, so that I can identify students who may need additional support.

#### Acceptance Criteria

1. WHEN computing rolling accuracy prediction, THE Analytics_Engine SHALL use a 5-session window
2. WHEN a student has fewer than 5 sessions, THE System SHALL return default values with confidence 0.0
3. WHEN computing the prediction, THE System SHALL apply linear regression to recent accuracy values
4. THE Analytics_Engine SHALL clamp predicted accuracy between 0.0 and 1.0
5. WHEN predicted accuracy is below 0.6, THE System SHALL set risk_level to "high"
6. WHEN predicted accuracy is between 0.6 and 0.75, THE System SHALL set risk_level to "medium"
7. WHEN predicted accuracy is above 0.75, THE System SHALL set risk_level to "low"
8. THE Analytics_Engine SHALL compute confidence score using R² metric

### Requirement 3: Adaptive Difficulty Signal Computation

**User Story:** As a teacher, I want adaptive difficulty recommendations for each module, so that I can adjust challenge levels appropriately.

#### Acceptance Criteria

1. WHEN computing adaptive difficulty signals, THE Analytics_Engine SHALL use a 3-session window per module
2. WHEN a module has fewer than 3 sessions, THE System SHALL return "maintain" signal
3. WHEN average accuracy is >= 0.85 AND standard deviation is < 0.1, THE System SHALL return "upgrade" signal
4. WHEN average accuracy is < 0.6 OR standard deviation is > 0.2, THE System SHALL return "downgrade" signal
5. WHEN performance is between thresholds, THE System SHALL return "maintain" signal
6. THE System SHALL compute signals independently for each module

### Requirement 4: Engagement Dropoff Calculation

**User Story:** As a teacher, I want to see which modules have high dropout rates, so that I can identify engagement issues.

#### Acceptance Criteria

1. WHEN computing engagement dropoff, THE Analytics_Engine SHALL calculate ratio of incomplete sessions to total sessions per module
2. THE System SHALL return dropoff values between 0.0 and 1.0
3. WHEN a module has no sessions, THE System SHALL return dropoff value of 0.0
4. THE Analytics_Engine SHALL compute dropoff independently for each module

### Requirement 5: At-Risk Student Identification

**User Story:** As a teacher, I want to identify at-risk students automatically, so that I can provide timely intervention.

#### Acceptance Criteria

1. WHEN computing predictive signals, THE Analytics_Engine SHALL set at_risk_flag to true IF average accuracy in last 5 sessions is below 0.6
2. WHEN a student has fewer than 5 sessions, THE System SHALL set at_risk_flag to false
3. THE System SHALL include at_risk_flag in PredictiveSignals output

### Requirement 6: Anomaly Detection

**User Story:** As a teacher, I want to be alerted when a student's performance suddenly drops, so that I can investigate potential issues.

#### Acceptance Criteria

1. WHEN computing predictive signals, THE Analytics_Engine SHALL set anomaly_detected to true IF current accuracy drops more than 20% below rolling average
2. WHEN insufficient data exists for rolling average, THE System SHALL set anomaly_detected to false
3. THE System SHALL include anomaly_detected in PredictiveSignals output

### Requirement 7: Class Aggregate Computation

**User Story:** As a teacher, I want to see class-wide statistics, so that I can understand overall performance trends.

#### Acceptance Criteria

1. WHEN computing class aggregates, THE Analytics_Engine SHALL calculate average accuracy per module across all students
2. THE System SHALL compute average accuracy per week for trend analysis
3. THE System SHALL count total sessions completed and determine trend (increasing/decreasing/stable)
4. THE System SHALL identify all students with at_risk_flag set to true
5. THE System SHALL calculate average session duration vs target duration per module

### Requirement 8: Emotion Confusion Matrix Extraction

**User Story:** As a teacher, I want to see which emotions students confuse most often, so that I can provide targeted empathy training.

#### Acceptance Criteria

1. WHEN extracting emotion confusion matrix, THE System SHALL process module_extras from empathy_training sessions
2. THE System SHALL only record mismatches where shown emotion differs from chosen emotion
3. THE System SHALL count occurrences of each confusion pair
4. WHEN no empathy training sessions exist, THE System SHALL return empty dictionary
5. THE System SHALL validate that all emotion names are valid before recording

### Requirement 9: Clue Dependency Score Calculation

**User Story:** As a teacher, I want to see how many clues students need for riddles, so that I can assess their deductive reasoning skills.

#### Acceptance Criteria

1. WHEN calculating clue dependency, THE System SHALL process module_extras from whos_that sessions
2. THE System SHALL compute average number of clues used per riddle
3. THE System SHALL identify students with high clue dependency (above class average)
4. WHEN no Who's That sessions exist, THE System SHALL return empty data

### Requirement 10: Wrong Bin Pattern Extraction

**User Story:** As a teacher, I want to see common categorization errors, so that I can address conceptual misunderstandings.

#### Acceptance Criteria

1. WHEN extracting wrong bin patterns, THE System SHALL process module_extras from grab_sort sessions
2. THE System SHALL count occurrences of each incorrect categorization (item → wrong_bin)
3. THE System SHALL return top 10 most common errors
4. WHEN no Grab & Sort sessions exist, THE System SHALL return empty dictionary

### Requirement 11: Teacher Dashboard Generation

**User Story:** As a teacher, I want a comprehensive dashboard showing all analytics tiers, so that I can make informed instructional decisions.

#### Acceptance Criteria

1. WHEN generating teacher dashboard, THE Teacher_Dashboard SHALL render all 4 tiers in a single PNG image
2. THE System SHALL render Tier 1 (Class Overview) with 4 key metrics
3. THE System SHALL render Tier 2 (Module Performance) with accuracy heatmap and time-to-answer charts
4. THE System SHALL render Tier 3 (Module-Specific Signals) with confusion matrix, clue dependency, and wrong-bin map
5. THE System SHALL render Tier 4 (Per-Student Breakdown) with progress table, 7-day sparklines, and anomaly flags
6. THE System SHALL use green color coding for good performance and red for needs help
7. THE System SHALL save PNG to data/reports/{student_name}/teacher_dashboard.png
8. WHEN generation fails, THE System SHALL log error and return None without crashing

### Requirement 12: Student Dashboard Generation

**User Story:** As a student, I want to see my progress in a fun and encouraging way, so that I stay motivated to learn.

#### Acceptance Criteria

1. WHEN generating student dashboard, THE Student_Dashboard SHALL render progress and rewards section
2. THE System SHALL display current XP, level, and XP needed for next level
3. THE System SHALL show all earned badges with icons and dates
4. THE System SHALL display questions answered (correct/total/today)
5. THE System SHALL show current streak and best streak
6. THE System SHALL render per-module mini stats with star ratings (1-3 stars)
7. THE System SHALL recommend next module with child-friendly reason including emoji
8. THE System SHALL use bright colors and engaging visual elements
9. THE System SHALL save PNG to data/reports/{student_name}/student_dashboard.png

### Requirement 13: XP and Level Calculation

**User Story:** As a student, I want to earn XP and level up, so that I feel a sense of progression and achievement.

#### Acceptance Criteria

1. WHEN calculating XP, THE System SHALL award 10 XP per correct answer
2. THE System SHALL calculate level as floor(XP / 300) + 1
3. THE System SHALL ensure XP is non-negative
4. THE System SHALL ensure level starts at 1
5. WHEN XP increases, THE System SHALL ensure level never decreases

### Requirement 14: Badge Earning Logic

**User Story:** As a student, I want to earn badges for achievements, so that I can celebrate my accomplishments.

#### Acceptance Criteria

1. WHEN a student maintains a 7-day streak, THE System SHALL award "7-Day Streak" badge with 🔥 icon
2. WHEN a student achieves 90% accuracy across 10 sessions, THE System SHALL award "Accuracy Master" badge with 🎯 icon
3. WHEN a student averages under 3 seconds per question across 10 sessions, THE System SHALL award "Speed Demon" badge with ⚡ icon
4. THE System SHALL record badge earned date
5. THE System SHALL not award duplicate badges

### Requirement 15: Star Rating Calculation

**User Story:** As a student, I want to see star ratings for each module, so that I know which areas I'm excelling in.

#### Acceptance Criteria

1. WHEN calculating star rating, THE System SHALL award 3 stars IF module accuracy >= 0.85
2. WHEN module accuracy is between 0.70 and 0.85, THE System SHALL award 2 stars
3. WHEN module accuracy is below 0.70, THE System SHALL award 1 star
4. THE System SHALL ensure star rating is between 1 and 3
5. WHEN no sessions exist for a module, THE System SHALL award 1 star

### Requirement 16: Module Recommendation Logic

**User Story:** As a student, I want personalized module recommendations, so that I know what to play next.

#### Acceptance Criteria

1. WHEN recommending next module, THE System SHALL prioritize the weakest module (lowest accuracy)
2. WHEN all modules have similar accuracy, THE System SHALL recommend least recently played module
3. THE System SHALL generate child-friendly reason with emoji
4. THE System SHALL ensure recommended module is one of the 7 valid modules
5. THE System SHALL return tuple of (module_name, reason)

### Requirement 17: Dashboard Generator Orchestration

**User Story:** As a user, I want all dashboards generated with a single action, so that I can quickly access all reports.

#### Acceptance Criteria

1. WHEN generate_all_dashboards is called, THE Dashboard_Generator SHALL generate teacher dashboard
2. THE System SHALL generate student dashboard
3. THE System SHALL generate existing dashboards (velocity, milestone, difficulty)
4. THE System SHALL return dictionary with all dashboard file paths
5. THE System SHALL ensure all returned paths point to existing PNG files
6. THE System SHALL open reports folder automatically after generation
7. WHEN any dashboard generation fails, THE System SHALL log error but continue with remaining dashboards

### Requirement 18: File System Organization

**User Story:** As a teacher, I want all student reports organized in named folders, so that I can easily find and share them.

#### Acceptance Criteria

1. WHEN saving dashboards, THE System SHALL create folder at data/reports/{student_name}/
2. THE System SHALL sanitize student names to remove special characters
3. THE System SHALL ensure folder exists before saving files
4. THE System SHALL use consistent naming convention for all dashboard files
5. WHEN folder creation fails, THE System SHALL attempt to save to temporary directory

### Requirement 19: Error Handling for Insufficient Data

**User Story:** As a system, I want to handle insufficient data gracefully, so that dashboards can be generated even for new students.

#### Acceptance Criteria

1. WHEN a student has fewer than 5 sessions, THE System SHALL display "Not enough data yet" for rolling accuracy prediction
2. THE System SHALL compute other metrics with available data
3. THE System SHALL not crash or raise exceptions due to insufficient data
4. THE System SHALL log warnings for missing data scenarios

### Requirement 20: Error Handling for Missing Module Extras

**User Story:** As a system, I want to handle missing module_extras gracefully, so that core analytics remain available.

#### Acceptance Criteria

1. WHEN module_extras field is missing, THE System SHALL return empty dictionaries for module-specific signals
2. THE System SHALL display "No data" for emotion confusion matrix, clue dependency, and wrong-bin map
3. THE System SHALL continue to display core metrics (accuracy, duration, score)
4. THE System SHALL log warning about missing module_extras

### Requirement 21: Error Handling for File System Failures

**User Story:** As a system, I want to handle file system errors gracefully, so that users receive helpful error messages.

#### Acceptance Criteria

1. WHEN PNG file cannot be written, THE System SHALL log error with full traceback
2. THE System SHALL display user-friendly error message with reason
3. THE System SHALL attempt to save to temporary directory as fallback
4. THE System SHALL not crash the application

### Requirement 22: Error Handling for Invalid Child ID

**User Story:** As a system, I want to validate child IDs before processing, so that users receive clear feedback for invalid inputs.

#### Acceptance Criteria

1. WHEN child_id does not exist in session data, THE System SHALL return empty dictionary
2. THE System SHALL display error message "No session data found for child: {child_id}"
3. THE System SHALL suggest playing at least one game session
4. THE System SHALL return gracefully without generating files

### Requirement 23: Performance Optimization for Session Loading

**User Story:** As a system, I want to load session data efficiently, so that dashboard generation is fast.

#### Acceptance Criteria

1. WHEN loading sessions, THE System SHALL cache session data in memory after first load
2. THE System SHALL use generators for session iteration to reduce memory usage
3. THE System SHALL limit session history to last 100 sessions per child
4. WHEN generating dashboards for single student, THE System SHALL complete in under 2 seconds

### Requirement 24: Performance Optimization for Rendering

**User Story:** As a system, I want to render dashboards efficiently, so that users don't experience long wait times.

#### Acceptance Criteria

1. WHEN rendering dashboards, THE System SHALL use matplotlib Agg backend for faster non-interactive rendering
2. THE System SHALL limit sparkline resolution to 30 points maximum
3. THE System SHALL clear matplotlib figures after saving to free memory
4. WHEN generating all 5 dashboards, THE System SHALL complete in under 10 seconds

### Requirement 25: Data Privacy and Security

**User Story:** As a system administrator, I want student data protected, so that privacy is maintained.

#### Acceptance Criteria

1. THE System SHALL store all session files locally without cloud upload
2. THE System SHALL use child_id (UUID) as primary identifier in session files
3. THE System SHALL sanitize student names in file paths to remove special characters
4. THE System SHALL not include personally identifiable information in error logs
5. THE System SHALL validate all file paths to prevent directory traversal attacks
6. THE System SHALL restrict write access to data/reports/ directory only

### Requirement 26: Input Validation

**User Story:** As a system, I want to validate all inputs, so that malicious or malformed data cannot crash the system.

#### Acceptance Criteria

1. WHEN processing session files, THE System SHALL validate JSON structure against schema
2. THE System SHALL use try-except blocks around all file I/O operations
3. THE System SHALL sanitize all user inputs (child_id, module_name) before use
4. THE System SHALL validate accuracy values are between 0.0 and 1.0
5. THE System SHALL limit session file size to prevent memory exhaustion

### Requirement 27: Teacher Authentication Integration

**User Story:** As a teacher, I want teacher dashboards protected by authentication, so that students cannot access sensitive information.

#### Acceptance Criteria

1. WHEN generating teacher dashboard, THE System SHALL integrate with existing teacher_auth.py
2. THE System SHALL require teacher password before generating teacher dashboards
3. THE System SHALL allow student dashboards to be generated without authentication
4. THE System SHALL log all dashboard generation attempts for audit trail

### Requirement 28: Integration with Main Launcher

**User Story:** As a user, I want to generate dashboards from the main launcher, so that I have a seamless experience.

#### Acceptance Criteria

1. WHEN user clicks "Dashboard" button in main.py, THE System SHALL call Dashboard_Generator.generate_all_dashboards()
2. THE System SHALL pass current child_id to dashboard generator
3. THE System SHALL display progress indicator during generation
4. WHEN generation completes, THE System SHALL open reports folder automatically
5. WHEN generation fails, THE System SHALL display error dialog with helpful message

### Requirement 29: Matplotlib Dependency Handling

**User Story:** As a system, I want to handle missing matplotlib gracefully, so that users receive clear installation instructions.

#### Acceptance Criteria

1. WHEN matplotlib is not installed, THE System SHALL display error message with installation command
2. THE System SHALL log error and return None without crashing
3. THE System SHALL show user-friendly error dialog in main launcher
4. THE error message SHALL include "pip install matplotlib" command

### Requirement 30: Predictive Signals Data Structure

**User Story:** As a developer, I want predictive signals returned in a consistent structure, so that downstream components can rely on the format.

#### Acceptance Criteria

1. THE Analytics_Engine SHALL return PredictiveSignals as TypedDict
2. THE predicted_accuracy field SHALL contain next_session, confidence, and risk_level keys
3. THE engagement_dropoff field SHALL contain module names as keys and float values
4. THE adaptive_difficulty_signal field SHALL contain module names as keys and signal strings
5. THE at_risk_flag and anomaly_detected fields SHALL be boolean values
