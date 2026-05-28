# Bugfix Requirements Document

## Introduction

The Shape and Color Matching module experiences two critical issues:

1. **Temporal Stability Issues (PARTIALLY FIXED)**: Detection results rapidly switch between different shapes/colors (flickering), making it difficult for children to successfully match targets.

2. **Classification Accuracy Issues (NEW)**: Even when detection is temporally stable (not flickering), the identified shape is frequently incorrect. Circles are detected as Squares, Triangles as Circles, Squares as Rectangles, etc.

### Root Causes

**Temporal Stability (Partially Addressed):**
- History window sizes too small (8 frames for shapes, 6 for colors at 30 FPS = 0.2-0.27 seconds)
- Majority vote threshold of 40% allows rapid switching between detections
- Multiple thresholding strategies produce conflicting results without proper weighting
- No hysteresis or debouncing to prevent rapid state changes
- Confidence scores fluctuate frame-to-frame without smoothing

**Classification Accuracy (NEW):**
- Confidence threshold (0.35) may be too low, accepting incorrect detections
- Scoring weights may be imbalanced, favoring wrong shapes
- Aspect ratio boundaries (Square vs Rectangle at 0.88) may be miscalibrated
- Vertex counting reliability issues with multi-epsilon approach
- Circularity thresholds (0.82, 0.72) may be too strict for hand-held physical shapes
- Hu moment matching weight (0.15-0.20) may be insufficient for discrimination

## Bug Analysis

### Current Behavior (Defect)

#### Temporal Stability Issues (Partially Fixed)

1.1 WHEN a child holds a physical shape steady in front of the camera THEN the system rapidly switches between different shape identifications (e.g., Circle → Triangle → Circle → Square) within 1-2 seconds

1.2 WHEN a child holds a colored object steady in front of the camera THEN the system rapidly switches between different color identifications (e.g., Red → Orange → Red → Yellow) within 1-2 seconds

1.3 WHEN detection history contains only 8 frames for shapes (0.27 seconds at 30 FPS) THEN the system cannot maintain stable detection across brief lighting variations or minor hand movements

1.4 WHEN detection history contains only 6 frames for colors (0.2 seconds at 30 FPS) THEN the system cannot maintain stable detection across brief lighting variations or minor hand movements

1.5 WHEN the majority vote threshold is 40% THEN a detection can win with only 3-4 frames out of 8, allowing rapid oscillation between two competing detections

1.6 WHEN multiple thresholding strategies produce conflicting shape results frame-to-frame THEN the system picks different "best" results each frame without considering temporal consistency

1.7 WHEN confidence/similarity scores fluctuate frame-to-frame without smoothing THEN the hold timer resets frequently, preventing successful matches even when the correct object is held

1.8 WHEN there is no hysteresis mechanism THEN the system switches to a new detection immediately upon a single frame change, causing visible flickering in the UI

#### Classification Accuracy Issues (NEW)

1.9 WHEN a physical Circle is held up to the camera THEN the system detects it as Square or Triangle instead of Circle

1.10 WHEN a physical Triangle is held up to the camera THEN the system detects it as Circle instead of Triangle

1.11 WHEN a physical Square is held up to the camera THEN the system detects it as Rectangle instead of Square

1.12 WHEN a physical Rectangle is held up to the camera THEN the system detects it as Square instead of Rectangle

1.13 WHEN the confidence threshold is 0.35 THEN the system accepts low-confidence incorrect detections that should be rejected as "Unknown"

1.14 WHEN Circle scoring relies on circularity thresholds of 0.82 and 0.72 THEN hand-held physical circles with slight imperfections are rejected, causing misclassification

1.15 WHEN Square vs Rectangle discrimination uses aspect ratio boundary at 0.88 THEN shapes near this boundary are frequently misclassified

1.16 WHEN Hu moment matching weight is only 0.15-0.20 of total score THEN shape-specific geometric features are not weighted heavily enough to distinguish similar shapes

1.17 WHEN multi-epsilon vertex counting uses 7 different epsilon values THEN the weighted voting may produce incorrect vertex counts, leading to wrong shape classification

1.18 WHEN classification accuracy is poor THEN even with stable temporal detection (no flickering), children cannot successfully match targets because the wrong shape is consistently detected

### Expected Behavior (Correct)

#### Temporal Stability Fixes (Partially Implemented)

2.1 WHEN a child holds a physical shape steady in front of the camera THEN the system SHALL maintain a stable shape identification for at least 2-3 seconds without flickering

2.2 WHEN a child holds a colored object steady in front of the camera THEN the system SHALL maintain a stable color identification for at least 2-3 seconds without flickering

2.3 WHEN detection history is increased to 20-30 frames for shapes (0.67-1.0 seconds at 30 FPS) THEN the system SHALL maintain stable detection across brief lighting variations and minor hand movements

2.4 WHEN detection history is increased to 15-20 frames for colors (0.5-0.67 seconds at 30 FPS) THEN the system SHALL maintain stable detection across brief lighting variations and minor hand movements

2.5 WHEN the majority vote threshold is increased to 60-70% THEN a detection SHALL require strong consensus (12-14 frames out of 20) before being confirmed, preventing rapid oscillation

2.6 WHEN multiple thresholding strategies produce conflicting shape results THEN the system SHALL apply temporal consistency weighting that favors the currently detected shape, reducing frame-to-frame switching

2.7 WHEN confidence/similarity scores are smoothed using exponential moving average or similar technique THEN the hold timer SHALL accumulate steadily when the correct object is held, enabling successful matches

2.8 WHEN a hysteresis mechanism is implemented THEN the system SHALL require sustained evidence (e.g., 5-10 consecutive frames) before switching to a different detection, eliminating visible flickering

#### Classification Accuracy Fixes (NEW)

2.9 WHEN a physical Circle is held up to the camera THEN the system SHALL detect it as Circle with >90% accuracy

2.10 WHEN a physical Triangle is held up to the camera THEN the system SHALL detect it as Triangle with >90% accuracy

2.11 WHEN a physical Square is held up to the camera THEN the system SHALL detect it as Square with >90% accuracy

2.12 WHEN a physical Rectangle is held up to the camera THEN the system SHALL detect it as Rectangle with >90% accuracy

2.13 WHEN the confidence threshold is calibrated appropriately (e.g., 0.40-0.45) THEN the system SHALL reject low-confidence incorrect detections and return "Unknown" instead

2.14 WHEN Circle scoring uses relaxed circularity thresholds (e.g., 0.75-0.80) THEN hand-held physical circles with slight imperfections SHALL be correctly detected as Circle

2.15 WHEN Square vs Rectangle discrimination is tuned THEN shapes with aspect ratio near the boundary SHALL be classified correctly based on additional features (angles, Hu moments)

2.16 WHEN Hu moment matching weight is increased (e.g., 0.25-0.35) THEN shape-specific geometric features SHALL be weighted more heavily to distinguish similar shapes

2.17 WHEN multi-epsilon vertex counting is calibrated THEN the weighted voting SHALL produce correct vertex counts that lead to accurate shape classification

2.18 WHEN classification accuracy is >90% THEN children SHALL successfully match targets because the correct shape is consistently detected

### Unchanged Behavior (Regression Prevention)

#### Core Functionality Preservation

3.1 WHEN a child changes from one shape to a different shape THEN the system SHALL CONTINUE TO detect the new shape within 1-2 seconds (responsive to legitimate changes)

3.2 WHEN a child changes from one color to a different color THEN the system SHALL CONTINUE TO detect the new color within 1-2 seconds (responsive to legitimate changes)

3.3 WHEN lighting conditions are challenging (shadows, mixed lighting, dim rooms) THEN the system SHALL CONTINUE TO use CLAHE normalization and multiple thresholding strategies for robust detection

3.4 WHEN the camera captures frames at 30 FPS THEN the system SHALL CONTINUE TO process detection at the same frame rate without performance degradation

3.5 WHEN a shape or color is successfully matched (hold timer reaches threshold) THEN the system SHALL CONTINUE TO award points and advance to the next round

3.6 WHEN no valid object is detected in the frame THEN the system SHALL CONTINUE TO show "Unknown" or no detection without crashing

3.7 WHEN the minimum area threshold filters noise THEN the system SHALL CONTINUE TO ignore small contours that are not valid shapes

3.8 WHEN the similarity meter displays real-time match quality THEN the system SHALL CONTINUE TO update smoothly and provide visual feedback to the user

#### Existing Stability Fixes Preservation

3.9 WHEN the existing temporal stability fixes are in place (history=25, hysteresis=8, EMA smoothing) THEN the system SHALL CONTINUE TO provide stable detection without flickering

3.10 WHEN the existing CLAHE settings are configured (clipLimit=4.0, tileGridSize=6×6) THEN the system SHALL CONTINUE TO normalize lighting effectively

3.11 WHEN the existing bilateral filter settings are configured (sigma=90) THEN the system SHALL CONTINUE TO reduce noise while preserving edges

3.12 WHEN the existing 7 thresholding strategies are used THEN the system SHALL CONTINUE TO handle varied lighting conditions

3.13 WHEN the existing background spam prevention is active (min_area=0.8%, edge rejection) THEN the system SHALL CONTINUE TO filter out frame borders and background noise

3.14 WHEN the existing Square vs Rectangle discrimination is tuned (aspect ratio boundary at 0.88) THEN the system SHALL CONTINUE TO distinguish between these shapes based on aspect ratio
