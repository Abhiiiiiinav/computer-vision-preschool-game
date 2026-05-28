# Implementation Plan: Enhanced Analytics Dashboard System

## Overview

This implementation plan builds the Enhanced Analytics Dashboard System with three layers: Teacher Dashboard (4-tier analytics), Student Dashboard (child-friendly), and Analytics Engine (predictive signals). The system leverages existing session_analytics.py and session_schema.py infrastructure, extracting module-specific signals from module_extras JSON field to generate PNG reports saved to data/reports/{student_name}/.

## Tasks

- [x] 1. Set up analytics engine foundation
  - [x] 1.1 Create analytics_engine.py with AnalyticsEngine class
    - Implement __init__ with SessionAnalytics integration
    - Define PredictiveSignals TypedDict data model
    - Define ClassAggregates TypedDict data model
    - Add scipy dependency for linear regression
    - _Requirements: Design Section "Component 1: AnalyticsEngine"_
  
  - [ ]* 1.2 Write unit tests for AnalyticsEngine initialization
    - Test initialization with default sessions_dir
    - Test initialization with custom sessions_dir
    - Test SessionAnalytics integration
    - _Requirements: Design Section "Testing Strategy - Unit Testing"_

- [x] 2. Implement rolling accuracy prediction
  - [x] 2.1 Implement compute_rolling_accuracy_model() method
    - Load last N sessions (default window=5)
    - Extract accuracy values and validate bounds (0.0-1.0)
    - Compute linear regression (slope, intercept)
    - Predict next session accuracy with clamping
    - Calculate confidence (R² score)
    - Determine risk level (low/medium/high based on thresholds)
    - Return prediction dictionary with trend
    - _Requirements: Design Section "Rolling Accuracy Prediction Algorithm", Property 1, Property 2_
  
  - [ ]* 2.2 Write property test for accuracy prediction bounds
    - **Property 1: Accuracy Bounds**
    - **Validates: All predicted accuracies are between 0.0 and 1.0**
    - Use Hypothesis to generate random session histories
    - Assert 0.0 <= predicted_accuracy <= 1.0 for all inputs
    - _Requirements: Design Property 1_
  
  - [ ]* 2.3 Write unit tests for rolling accuracy edge cases
    - Test with exactly 5 sessions (minimum window)
    - Test with flat accuracy (all same value)
    - Test with alternating accuracy (high variance)
    - Test with insufficient data (<5 sessions)
    - Test risk level thresholds (0.59, 0.74, 0.85)
    - _Requirements: Design Section "Testing Strategy - Unit Testing"_

- [x] 3. Implement adaptive difficulty and engagement signals
  - [x] 3.1 Implement compute_adaptive_difficulty_signal() method
    - Group sessions by module
    - For each module, get last N sessions (default window=3)
    - Calculate average accuracy and standard deviation
    - Determine signal: upgrade (avg>=0.85, std<0.1), downgrade (avg<0.6 or std>0.2), maintain (else)
    - Return signals dictionary per module
    - _Requirements: Design Section "Adaptive Difficulty Signal Algorithm", Property 4_
  
  - [x] 3.2 Implement compute_engagement_dropoff() method
    - Calculate sessions started vs completed per module
    - Compute dropoff rate (1 - completed/started)
    - Return dropoff dictionary per module
    - _Requirements: Design Section "Component 1: AnalyticsEngine", Property 9_
  
  - [ ]* 3.3 Write unit tests for adaptive difficulty signals
    - Test upgrade signal (high accuracy, low variance)
    - Test downgrade signal (low accuracy or high variance)
    - Test maintain signal (moderate performance)
    - Test with insufficient data (<3 sessions)
    - _Requirements: Design Section "Testing Strategy - Unit Testing"_

- [x] 4. Implement predictive signals orchestration
  - [x] 4.1 Implement compute_predictive_signals() method
    - Call compute_rolling_accuracy_model()
    - Call compute_engagement_dropoff()
    - Call compute_adaptive_difficulty_signal()
    - Compute at_risk_flag (accuracy <60% in last 5 sessions)
    - Compute anomaly_detected (accuracy drop >20% vs rolling avg)
    - Return complete PredictiveSignals dictionary
    - _Requirements: Design Section "Function 1: AnalyticsEngine.compute_predictive_signals()", Property 10_
  
  - [x] 4.2 Implement compute_class_aggregates() method
    - Accept list of child_ids
    - Compute avg_accuracy_per_module across all students
    - Compute avg_accuracy_per_week (last 4 weeks)
    - Calculate sessions_completed_count and trend
    - Identify students_at_risk (accuracy <60%)
    - Compute avg_session_duration_vs_target
    - Return ClassAggregates dictionary
    - _Requirements: Design Section "Component 1: AnalyticsEngine", Model 2_
  
  - [ ]* 4.3 Write integration tests for predictive signals
    - Test with child having declining accuracy trend
    - Test at_risk_flag activation
    - Test anomaly_detected flag
    - Test with multiple modules
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_

- [x] 5. Checkpoint - Ensure analytics engine tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Create teacher dashboard visualization
  - [x] 6.1 Create teacher_dashboard.py with TeacherDashboard class
    - Implement __init__ with SessionAnalytics and AnalyticsEngine
    - Define TeacherDashboardData TypedDict
    - Set up matplotlib Agg backend for non-interactive rendering
    - _Requirements: Design Section "Component 2: TeacherDashboard"_
  
  - [x] 6.2 Implement render_class_overview() method
    - Create 2x2 subplot grid for 4 metrics
    - Render avg_accuracy_per_module bar chart (green/red color coding)
    - Render avg_accuracy_per_week line chart with trend arrow
    - Render sessions_completed count with trend indicator
    - Render students_at_risk list with red highlighting
    - Display avg_session_duration vs target comparison
    - _Requirements: Design Section "Component 2: TeacherDashboard", Model 3 class_overview_
  
  - [x] 6.3 Implement render_module_performance() method
    - Create accuracy heatmap (modules x students)
    - Use green-yellow-red color gradient
    - Display avg_time_to_answer per module per student
    - Show difficulty_reached distribution (easy/medium/hard)
    - _Requirements: Design Section "Component 2: TeacherDashboard", Model 3 module_performance_
  
  - [x] 6.4 Implement render_module_specific_signals() method
    - Extract emotion_confusion_matrix from SessionAnalytics
    - Render confusion matrix as heatmap (Empathy Training)
    - Display clue_dependency score with quadrant visualization (Who's That)
    - Show wrong_bin_map as bar chart (Grab & Sort)
    - Handle empty data gracefully ("No data" message)
    - _Requirements: Design Section "Component 2: TeacherDashboard", Model 3 module_specific_signals, Property 5_
  
  - [x] 6.5 Implement render_per_student_breakdown() method
    - Create table with columns: name, accuracy, streak, weakest_module, last_active
    - Add 7-day sparklines for each student
    - Flag anomalies with red indicator
    - Sort by accuracy (lowest first to highlight at-risk)
    - _Requirements: Design Section "Component 2: TeacherDashboard", Model 3 per_student_breakdown_
  
  - [x] 6.6 Implement generate() method
    - Create 4-panel figure layout (one per tier)
    - Call all render methods with appropriate data
    - Determine save path: data/reports/{student_name}/teacher_dashboard.png
    - Save figure as PNG with 150 DPI
    - Close figure to free memory
    - Return file path
    - _Requirements: Design Section "Function 2: TeacherDashboard.generate()", Property 3, Property 6_
  
  - [ ]* 6.7 Write unit tests for teacher dashboard rendering
    - Test with minimal data (1 session)
    - Test with full data (50+ sessions)
    - Test emotion confusion matrix with empty/full data
    - Test color coding (green for good, red for needs help)
    - Test file generation and path validation
    - _Requirements: Design Section "Testing Strategy - Unit Testing"_

- [x] 7. Create student dashboard visualization
  - [x] 7.1 Create student_dashboard.py with StudentDashboard class
    - Implement __init__ with SessionAnalytics and AnalyticsEngine
    - Define StudentDashboardData TypedDict
    - Set up matplotlib with child-friendly styling (bright colors, large fonts)
    - _Requirements: Design Section "Component 3: StudentDashboard"_
  
  - [x] 7.2 Implement calculate_xp_and_level() method
    - Calculate total XP from all sessions (score * accuracy)
    - Compute level: floor(xp / 300) + 1
    - Calculate XP earned this week
    - Calculate next_level_at threshold
    - Return (xp, level) tuple
    - _Requirements: Design Section "Component 3: StudentDashboard", Property 7_
  
  - [x] 7.3 Implement get_badges_earned() method
    - Check for 7-Day Streak badge (sessions on 7 consecutive days)
    - Check for Accuracy Master badge (accuracy >90% in 10 sessions)
    - Check for Speed Demon badge (avg time <3s per question in 10 sessions)
    - Return list of badge dictionaries with name, icon, earned_date
    - _Requirements: Design Section "Component 3: StudentDashboard", Model 4 progress_rewards_
  
  - [x] 7.4 Implement recommend_next_module() method
    - Get per-module accuracy from SessionAnalytics
    - Identify weakest module (lowest accuracy)
    - Generate child-friendly reason with emoji
    - Return (module_name, reason) tuple
    - _Requirements: Design Section "Function 3: StudentDashboard.recommend_next_module()", Model 4 per_module_stats_
  
  - [x] 7.5 Implement render_progress_rewards() method
    - Display XP bar with current level and progress to next level
    - Show badges earned with icons and dates
    - Display questions_answered (correct/total, today)
    - Show best_streak (all_time, today) with fire emoji
    - Use bright colors and large fonts
    - _Requirements: Design Section "Component 3: StudentDashboard", Model 4 progress_rewards_
  
  - [x] 7.6 Implement render_per_module_mini_stats() method
    - For each module, display star rating (1-3 stars from accuracy)
    - Show sessions_played count
    - Display last_played date
    - Highlight recommended_next module with special border
    - Use module icons/colors for visual appeal
    - _Requirements: Design Section "Component 3: StudentDashboard", Model 4 per_module_stats, Property 8_
  
  - [x] 7.7 Implement generate() method
    - Create 2-panel figure layout (progress + modules)
    - Call render_progress_rewards() and render_per_module_mini_stats()
    - Determine save path: data/reports/{student_name}/student_dashboard.png
    - Save figure as PNG with 150 DPI
    - Close figure to free memory
    - Return file path
    - _Requirements: Design Section "Component 3: StudentDashboard", Property 3, Property 6_
  
  - [ ]* 7.8 Write unit tests for student dashboard rendering
    - Test XP and level calculation (0 XP, 300 XP, 1500 XP)
    - Test badge earning logic
    - Test star rating calculation (accuracy 0.3, 0.6, 0.9)
    - Test module recommendation logic
    - Test child-friendly text generation
    - _Requirements: Design Section "Testing Strategy - Unit Testing"_

- [x] 8. Checkpoint - Ensure dashboard visualization tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Create dashboard generator orchestrator
  - [x] 9.1 Create dashboard_generator.py with DashboardGenerator class
    - Implement __init__ to initialize all components (SessionAnalytics, AnalyticsEngine, TeacherDashboard, StudentDashboard)
    - Import existing dashboard functions (velocity_dashboard, milestone_map, difficulty_chart)
    - _Requirements: Design Section "Component 4: DashboardGenerator"_
  
  - [x] 9.2 Implement generate_teacher_dashboard() method
    - Call AnalyticsEngine.compute_predictive_signals()
    - Call TeacherDashboard.generate()
    - Handle errors gracefully (log and return None)
    - Return file path
    - _Requirements: Design Section "Component 4: DashboardGenerator"_
  
  - [x] 9.3 Implement generate_student_dashboard() method
    - Call AnalyticsEngine.compute_predictive_signals()
    - Call StudentDashboard.generate()
    - Handle errors gracefully (log and return None)
    - Return file path
    - _Requirements: Design Section "Component 4: DashboardGenerator"_
  
  - [x] 9.4 Implement generate_existing_dashboards() method
    - Call velocity_dashboard.plot_velocity_dashboard()
    - Call milestone_map.plot_milestone_map()
    - Call difficulty_chart.plot_difficulty_history()
    - Collect all file paths
    - Return dictionary with paths
    - _Requirements: Design Section "Component 4: DashboardGenerator"_
  
  - [x] 9.5 Implement generate_all_dashboards() method
    - Validate child_id is non-empty
    - Call generate_teacher_dashboard()
    - Call generate_student_dashboard()
    - Call generate_existing_dashboards()
    - Collect all paths in dictionary
    - Call open_reports_folder()
    - Return dashboard_paths dictionary
    - _Requirements: Design Section "Function 4: DashboardGenerator.generate_all_dashboards()", Main Workflow Algorithm_
  
  - [x] 9.6 Implement open_reports_folder() method
    - Determine reports folder path: data/reports/{student_name}/
    - Use platform-specific command to open folder (os.startfile on Windows, open on macOS, xdg-open on Linux)
    - Handle errors gracefully (log and continue)
    - _Requirements: Design Section "Component 4: DashboardGenerator"_
  
  - [ ]* 9.7 Write integration tests for dashboard generator
    - Test generate_all_dashboards() with valid child_id
    - Test error handling for invalid child_id
    - Test folder creation and file naming
    - Verify all 5 PNG files are created
    - Verify folder structure matches expected pattern
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_

- [x] 10. Integrate with main.py launcher
  - [x] 10.1 Add Dashboard button to main.py UI
    - Add button to student profile screen
    - Position below existing buttons
    - Use analytics icon or chart emoji
    - _Requirements: Design Context "Integration with main.py launcher"_
  
  - [x] 10.2 Implement dashboard button click handler
    - Import DashboardGenerator
    - Get current child_id from profile
    - Call generator.generate_all_dashboards(child_id)
    - Show loading message during generation
    - Display success message with file count
    - Handle errors and show user-friendly error dialog
    - _Requirements: Design Section "Example 1: Generate All Dashboards from Main Launcher"_
  
  - [ ]* 10.3 Write integration test for main.py dashboard button
    - Launch main.py
    - Select test child
    - Click Dashboard button
    - Verify all dashboards generate without errors
    - Verify reports folder opens automatically
    - Verify no pygame/matplotlib conflicts
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_

- [x] 11. Add error handling and edge cases
  - [x] 11.1 Handle insufficient session data
    - Check if child has <5 sessions before rolling accuracy prediction
    - Return default values: {"next_session": 0.5, "confidence": 0.0, "risk_level": "unknown"}
    - Display "Not enough data yet" message on dashboards
    - _Requirements: Design Section "Error Scenario 1: Insufficient Session Data"_
  
  - [x] 11.2 Handle missing module_extras field
    - Check if session has module_extras before extraction
    - Return empty dictionaries for module-specific signals
    - Display "No data" message for emotion confusion, clue dependency, wrong-bin map
    - Log warning but continue with available data
    - _Requirements: Design Section "Error Scenario 2: Missing module_extras Field"_
  
  - [x] 11.3 Handle file system write failures
    - Wrap all file write operations in try-except blocks
    - Log error with full traceback
    - Show user error message: "Failed to generate dashboard: [reason]"
    - Attempt to save to temporary directory as fallback
    - _Requirements: Design Section "Error Scenario 3: File System Write Failure"_
  
  - [x] 11.4 Handle invalid child_id
    - Validate child_id exists in session data before processing
    - Return empty dictionary if no sessions found
    - Show error message: "No session data found for child: {child_id}"
    - Suggest playing at least one game session
    - _Requirements: Design Section "Error Scenario 4: Invalid Child ID"_
  
  - [x] 11.5 Handle matplotlib import failure
    - Wrap matplotlib import in try-except block
    - Show error message: "Dashboard generation requires matplotlib. Install with: pip install matplotlib"
    - Return None from generate methods
    - Display user-friendly error dialog in main.py
    - _Requirements: Design Section "Error Scenario 5: Matplotlib Import Failure"_

- [x] 12. Add security and validation
  - [x] 12.1 Implement input validation
    - Validate child_id format (UUID or alphanumeric)
    - Validate accuracy values are between 0.0 and 1.0
    - Sanitize student names in file paths (remove special characters)
    - Validate session JSON files against schema before processing
    - _Requirements: Design Section "Security Considerations - Input Validation"_
  
  - [x] 12.2 Implement file system security
    - Validate all file paths to prevent directory traversal
    - Use os.path.join() for safe path construction
    - Restrict write access to data/reports/ directory only
    - Set appropriate file permissions (read/write for owner only)
    - _Requirements: Design Section "Security Considerations - File System Security"_
  
  - [x] 12.3 Integrate teacher authentication
    - Import teacher_auth.py
    - Require teacher password before generating teacher dashboards
    - Student dashboards remain always accessible
    - Log all dashboard generation attempts for audit trail
    - _Requirements: Design Section "Security Considerations - Teacher Authentication"_

- [x] 13. Optimize performance
  - [x] 13.1 Implement session data caching
    - Cache session data in memory after first load
    - Avoid repeated file I/O for same child_id
    - Clear cache when new sessions are logged
    - _Requirements: Design Section "Performance Considerations - Computation Performance"_
  
  - [x] 13.2 Optimize matplotlib rendering
    - Use Agg backend for non-interactive rendering
    - Reuse figure objects instead of creating new ones
    - Limit sparkline resolution to 30 points max
    - Use 150 DPI for faster rendering without quality loss
    - Explicitly close figures after saving to free memory
    - _Requirements: Design Section "Performance Considerations - Rendering Performance"_
  
  - [x] 13.3 Implement memory management
    - Use generators for session iteration
    - Clear matplotlib figures after saving
    - Limit session history to last 100 sessions per child
    - Monitor peak memory usage (<500MB target)
    - _Requirements: Design Section "Performance Considerations - Memory Considerations"_

- [x] 14. Create documentation and examples
  - [x] 14.1 Update TEACHER_DASHBOARD_GUIDE.md
    - Add section for new teacher dashboard (4-tier analytics)
    - Add section for new student dashboard (child-friendly)
    - Explain emotion confusion matrix interpretation
    - Explain clue dependency quadrants
    - Explain wrong-bin pattern analysis
    - Add screenshots of new dashboards
    - _Requirements: Design Context "Teacher-friendly visualizations"_
  
  - [x] 14.2 Create example usage scripts
    - Create example_generate_dashboards.py
    - Create example_predictive_signals.py
    - Create example_module_specific_signals.py
    - Add comments explaining each step
    - _Requirements: Design Section "Example Usage"_
  
  - [x] 14.3 Update README.md
    - Add Enhanced Analytics Dashboard System section
    - List new features (teacher dashboard, student dashboard, predictive signals)
    - Add installation instructions for scipy
    - Add usage instructions for Dashboard button
    - _Requirements: Design Context "Integration with main.py launcher"_

- [x] 15. Final checkpoint - End-to-end testing
  - [x] 15.1 Run complete end-to-end test
    - Create test child with 20 sessions across all 7 modules
    - Generate all dashboards via DashboardGenerator
    - Verify all 5 PNG files are created
    - Verify folder structure matches expected pattern
    - Verify file sizes are reasonable (>10KB, <5MB)
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_
  
  - [x] 15.2 Test module-specific signal extraction
    - Create test sessions with module_extras for all 7 modules
    - Extract emotion confusion matrix from empathy_training
    - Extract clue dependency from whos_that
    - Extract wrong-bin patterns from grab_sort
    - Verify all signals are correctly displayed on dashboards
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_
  
  - [x] 15.3 Test predictive signal integration
    - Create test child with declining accuracy trend
    - Compute predictive signals
    - Verify at-risk flag is set
    - Verify adaptive difficulty signal suggests downgrade
    - Verify teacher dashboard highlights student in red
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_
  
  - [x] 15.4 Test main launcher integration
    - Launch main.py
    - Select test child
    - Click Dashboard button
    - Verify all dashboards generate without errors
    - Verify reports folder opens automatically
    - Verify no pygame/matplotlib conflicts
    - _Requirements: Design Section "Testing Strategy - Integration Testing"_

- [x] 16. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements from the design document for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties from the design
- Unit tests validate specific examples and edge cases
- Integration tests validate end-to-end workflows
- The implementation uses Python (consistent with existing codebase)
- All dashboards save as PNG images to data/reports/{student_name}/
- Color coding: Green = Good, Red = Needs Help (teacher-friendly)
- Student dashboard uses child-friendly language and bright colors
- Teacher dashboard requires authentication (integrated with teacher_auth.py)
- Performance targets: <2s per student dashboard, <10s for all 5 dashboards
- Security: Local storage only, input validation, file path sanitization
