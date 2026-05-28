# Implementation Plan: Enhanced Ball Tracking System

## Overview

This implementation plan breaks down the Enhanced Ball Tracking System into discrete coding tasks. The system is a real-time computer vision application that tracks a colored ball and identifies which cell of a 3×3 grid it lands in. The implementation follows a modular pipeline architecture with 8 core modules, supporting utilities, and comprehensive testing.

The approach prioritizes:
- Incremental development with early validation
- Core functionality first, then optimization
- Testing integrated throughout (unit tests and property-based tests)
- Clear separation of concerns between modules

## Tasks

- [x] 1. Set up project structure and core interfaces
  - Create directory structure: `src/`, `tests/`, `config/`, `tools/`
  - Create `requirements.txt` with dependencies: opencv-python, numpy, pytest, hypothesis
  - Define core data models in `src/models.py`: Position, ImpactEvent, DetectionResult, SystemState, ImpactState, CameraState enums
  - Create base configuration schema in `src/config_manager.py` interface
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 2. Implement Configuration Manager
  - [x] 2.1 Create ConfigurationManager class with load/save methods
    - Implement JSON file reading/writing with error handling
    - Implement get/set methods for nested configuration access
    - Create default configuration template with all required parameters
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7_
  
  - [ ]* 2.2 Write unit tests for Configuration Manager
    - Test loading valid configuration file
    - Test handling missing configuration file (creates default)
    - Test handling corrupted JSON (error recovery)
    - Test get/set operations for nested keys
    - _Requirements: 8.7_

- [x] 3. Implement Detection Module
  - [x] 3.1 Create DetectionModule class with HSV color segmentation
    - Implement BGR to HSV conversion using cv2.cvtColor
    - Implement color thresholding with cv2.inRange
    - Implement morphological operations (erosion, dilation) for noise removal
    - Implement contour detection with cv2.findContours
    - Implement centroid calculation using cv2.moments
    - Return DetectionResult with centroid, contour area, and processing time
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_
  
  - [x] 3.2 Add runtime HSV range update method
    - Implement update_hsv_range() for dynamic calibration
    - _Requirements: 2.2_
  
  - [ ]* 3.3 Write unit tests for Detection Module
    - Test detection with synthetic frames containing colored circles
    - Test detection with no ball present (returns None)
    - Test detection with multiple contours (selects largest)
    - Test morphological noise filtering
    - Test performance requirement (<15ms per frame)
    - _Requirements: 2.8, 12.1_

- [ ] 4. Implement Tracking Module
  - [x] 4.1 Create TrackingModule class with trajectory management
    - Implement circular buffer using collections.deque(maxlen=30)
    - Implement update() method to append positions and track null count
    - Implement auto-clear when null_count >= 10
    - _Requirements: 3.1, 3.2, 3.4_
  
  - [x] 4.2 Implement position smoothing and velocity calculation
    - Implement get_smoothed_position() using moving average over last 5 positions
    - Implement get_velocity() using linear regression or simple delta
    - Implement get_trajectory() to return full history
    - _Requirements: 3.3, 3.5, 3.6_
  
  - [ ]* 4.3 Write unit tests for Tracking Module
    - Test trajectory buffer management (max 30 positions)
    - Test smoothing algorithm with synthetic noisy data
    - Test velocity calculation with known trajectories
    - Test auto-clear after 10 null detections
    - _Requirements: 3.2, 3.4_

- [ ] 5. Implement Calibration Module
  - [x] 5.1 Create CalibrationModule class with homography transformation
    - Implement calibrate() method using cv2.findHomography
    - Implement transform_point() using cv2.perspectiveTransform
    - Implement load_homography() and get_homography() for persistence
    - Implement is_calibrated() status check
    - _Requirements: 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  
  - [ ]* 5.2 Write unit tests for Calibration Module
    - Test homography computation with known point correspondences
    - Test point transformation accuracy
    - Test loading/saving homography matrix
    - Test performance requirement (<2ms per transformation)
    - _Requirements: 5.7, 12.3_
  
  - [ ]* 5.3 Write property test for calibration round-trip consistency
    - **Property 1: Round-trip coordinate transformation**
    - **Validates: Requirements 12.5**
    - Generate random points within surface bounds
    - Transform camera → surface → camera
    - Verify position remains within same grid cell

- [ ] 6. Implement Grid Mapper
  - [ ] 6.1 Create GridMapper class with cell mapping logic
    - Implement map_to_cell() with 3×3 grid division algorithm
    - Implement get_cell_bounds() for visualization support
    - Handle margin configuration for tolerance zones
    - Return None for out-of-bounds positions
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_
  
  - [ ]* 6.2 Write unit tests for Grid Mapper
    - Test all 9 grid cells with center points
    - Test boundary positions between cells
    - Test out-of-bounds positions (returns None)
    - Test margin handling
    - Test performance requirement (<1ms per mapping)
    - _Requirements: 6.6, 12.2_

- [ ] 7. Implement Impact Detector
  - [ ] 7.1 Create ImpactDetector class with state machine
    - Implement ImpactState enum (IDLE, MONITORING, DEBOUNCE)
    - Implement check_impact() with velocity threshold detection
    - Implement stationary confirmation logic (15 frames, 10px tolerance)
    - Implement debounce period (2 seconds)
    - Implement reset() method for testing
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [ ]* 7.2 Write unit tests for Impact Detector
    - Test state transitions (IDLE → MONITORING → DEBOUNCE → IDLE)
    - Test confirmation with stable position (15 frames)
    - Test reset when position moves >10px during monitoring
    - Test debounce period prevents duplicate detections
    - Test velocity threshold triggering
    - _Requirements: 4.1, 4.2, 4.3, 4.5, 4.6_

- [ ] 8. Implement Game Interface
  - [ ] 8.1 Create GameInterface class with event publishing
    - Implement register_callback() for external game integration
    - Implement publish_event() with JSON logging
    - Implement get_last_event() for status queries
    - Create ImpactEvent dataclass with all required fields
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_
  
  - [ ]* 8.2 Write unit tests for Game Interface
    - Test callback invocation with correct parameters
    - Test event logging to file (JSON Lines format)
    - Test get_last_event() returns most recent event
    - Test performance requirement (<5ms for publication)
    - _Requirements: 7.5_

- [ ] 9. Implement Camera Module with threading
  - [ ] 9.1 Create CameraModule class with threaded capture
    - Implement __init__() with cv2.VideoCapture initialization
    - Implement capture thread using threading.Thread
    - Implement thread-safe queue (maxsize=2) for frame passing
    - Implement start() with 3-second timeout
    - Implement get_frame() non-blocking retrieval
    - Implement stop() with thread join and resource cleanup
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.6_
  
  - [ ] 9.2 Add error handling and reconnection logic
    - Implement consecutive failure counter (threshold: 5)
    - Implement reinitialize() with 5-second retry interval
    - Implement is_running() status check
    - Add CameraState enum tracking
    - _Requirements: 1.5, 11.3_
  
  - [ ]* 9.3 Write unit tests for Camera Module
    - Test initialization success/failure scenarios
    - Test frame capture and queue management
    - Test reconnection after simulated camera disconnect
    - Test graceful shutdown and resource cleanup
    - _Requirements: 1.1, 1.2, 1.5_

- [ ] 10. Implement Debug Visualizer
  - [ ] 10.1 Create DebugVisualizer class with overlay rendering
    - Implement render() method with frame overlay
    - Draw ball centroid as green circle (10px radius)
    - Draw trajectory as blue polyline
    - Draw 3×3 grid lines in white
    - Highlight impacted cell in red (1 second duration)
    - Display FPS counter in top-left corner
    - Display current state text (IDLE/MONITORING/DEBOUNCE)
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_
  
  - [ ]* 10.2 Write unit tests for Debug Visualizer
    - Test overlay rendering doesn't crash with null inputs
    - Test grid line calculation matches GridMapper bounds
    - Test impact highlight timing (1 second duration)
    - _Requirements: 9.5_

- [ ] 11. Checkpoint - Verify all modules independently
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 12. Implement main orchestrator and pipeline integration
  - [ ] 12.1 Create BallTracker main class
    - Initialize all modules (Camera, Detection, Tracking, Impact, Calibration, Grid, Game, Config)
    - Load configuration from ConfigurationManager
    - Implement main processing loop: get_frame → detect → track → check_impact → calibrate → map_to_cell → publish_event
    - Implement threading model (main thread for pipeline, camera thread, optional debug thread)
    - Add mutex locks for shared state (trajectory, configuration)
    - Implement atomic shutdown flag
    - _Requirements: 1.1, 10.1, 10.2, 10.6_
  
  - [ ] 12.2 Add performance monitoring and logging
    - Track FPS and frame processing time
    - Log performance warnings when CPU usage >80%
    - Track detection rate (percentage of successful detections)
    - Implement SystemState dataclass for status queries
    - _Requirements: 10.1, 10.2, 10.5_
  
  - [ ] 12.3 Add error handling and graceful shutdown
    - Wrap pipeline in try-except with logging
    - Implement graceful shutdown on unrecoverable errors
    - Release all resources (camera, threads, files)
    - Provide error status through status query interface
    - _Requirements: 11.1, 11.2, 11.4, 11.5_

- [ ] 13. Create calibration tool
  - [ ] 13.1 Build interactive calibration utility
    - Create GUI window showing camera feed
    - Display 4 corner markers on projected surface
    - Capture mouse clicks for corner selection
    - Compute homography after 4 points collected
    - Save homography to configuration file
    - Display calibration success/failure message
    - _Requirements: 5.1, 5.2, 5.3_
  
  - [ ]* 13.2 Add calibration validation
    - Display transformed grid overlay after calibration
    - Allow user to verify alignment before saving
    - Provide option to recalibrate if alignment is incorrect
    - _Requirements: 5.1_

- [ ] 14. Create synthetic trajectory generator for testing
  - [ ] 14.1 Build test utility for trajectory generation
    - Generate parabolic trajectories simulating ball throws
    - Generate synthetic frames with colored ball at trajectory positions
    - Support configurable parameters (initial velocity, angle, gravity)
    - Export trajectory data for validation
    - _Requirements: 12.6_
  
  - [ ]* 14.2 Write integration test using synthetic trajectories
    - Feed synthetic frames through full pipeline
    - Verify correct grid cell detection at landing point
    - Verify impact timing matches expected landing frame
    - Verify no false positives during flight phase
    - _Requirements: 12.4_

- [ ] 15. Integration testing and end-to-end validation
  - [ ]* 15.1 Write integration test for complete pipeline
    - Test full flow: camera → detection → tracking → impact → calibration → grid → game
    - Use synthetic frames with known ball positions
    - Verify ImpactEvent published with correct grid index
    - Verify debounce period prevents duplicate events
    - _Requirements: 12.4_
  
  - [ ]* 15.2 Write integration test for error recovery
    - Simulate camera disconnect and verify reconnection
    - Simulate detection failures and verify trajectory clearing
    - Simulate invalid calibration and verify error handling
    - _Requirements: 11.2, 11.3_
  
  - [ ]* 15.3 Write performance integration test
    - Run pipeline with real camera for 60 seconds
    - Verify FPS >= 30 throughout test
    - Verify total latency <50ms per frame
    - Verify CPU usage warnings logged if >80%
    - _Requirements: 10.1, 10.2, 10.5_

- [ ] 16. Create command-line interface and entry point
  - [ ] 16.1 Build CLI with argument parsing
    - Add --config flag for configuration file path
    - Add --calibrate flag to launch calibration tool
    - Add --debug flag to enable visualization
    - Add --test flag to run with synthetic trajectories
    - Create main entry point in `src/main.py`
    - _Requirements: 8.1, 9.1_
  
  - [ ] 16.2 Add runtime controls
    - Implement keyboard shortcuts (q: quit, c: calibrate, d: toggle debug)
    - Display help text on startup
    - Log startup configuration summary
    - _Requirements: 9.1_

- [ ] 17. Documentation and deployment preparation
  - [ ] 17.1 Create README.md
    - Document installation instructions
    - Document calibration procedure
    - Document configuration file format
    - Document API for game integration (callback registration)
    - Include troubleshooting section
  
  - [ ] 17.2 Create example integration script
    - Demonstrate callback registration
    - Demonstrate event handling
    - Show how to integrate with external game logic
    - _Requirements: 7.3_
  
  - [ ] 17.3 Add inline code documentation
    - Add docstrings to all public methods
    - Add type hints to all function signatures
    - Add module-level documentation
    - Document performance characteristics

- [ ] 18. Final checkpoint - End-to-end validation
  - Run full test suite and verify all tests pass
  - Test with real camera hardware
  - Verify calibration tool works correctly
  - Verify debug visualization displays correctly
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property-based tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- Integration tests validate end-to-end system behavior
- The implementation uses Python with OpenCV, NumPy, and pytest/hypothesis for testing
- Threading model: main thread (pipeline), camera thread (capture), optional debug thread (visualization)
- Performance targets: 30 FPS, <50ms latency, <15ms detection, <2ms calibration, <1ms grid mapping
