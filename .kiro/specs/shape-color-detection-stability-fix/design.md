# Shape Detection Accuracy Bugfix Design

## Overview

The Shape Detector module contains 11 critical bugs that cause incorrect shape classification even when temporal stability is achieved. These bugs span logic errors, incorrect algorithm implementations, parameter tuning issues, and misleading code. The bugs are categorized by severity:

- **Category 1 — Critical Logic Bugs (4 bugs)**: Break core detection logic
- **Category 2 — Square vs Rectangle Confusion (2 bugs)**: Cause misclassification between similar shapes
- **Category 3 — Temporal Smoothing Design Issues (2 bugs)**: Prevent proper state transitions
- **Category 4 — Contour Processing Bugs (2 bugs)**: Inconsistent feature computation
- **Category 5 — UI / Display Bug (1 bug)**: Misleading parameter naming

This design addresses all 11 bugs with targeted fixes that preserve existing temporal stability improvements while dramatically improving classification accuracy.

## Glossary

- **Bug_Condition (C)**: The condition that triggers incorrect behavior in shape detection
- **Property (P)**: The desired correct behavior after the fix
- **Preservation**: Existing temporal stability mechanisms and detection pipeline that must remain unchanged
- **ShapeDetector**: The class in `modules/shape_matching/shape_detector.py` that performs shape classification
- **_majority_vote()**: Method that performs weighted voting across detection history
- **_classify_contour()**: Method that scores a contour against all shape candidates
- **Hysteresis**: Mechanism requiring sustained evidence before switching detected shapes
- **EMA (Exponential Moving Average)**: Smoothing technique for confidence scores
- **Hu Moments**: Shape descriptors used for reference contour matching
- **Epsilon**: Approximation tolerance for polygon vertex detection


## Bug Details

### Bug Condition

The bugs manifest across multiple scenarios in the shape detection pipeline. Each bug has a specific trigger condition:

**Bug 1: _majority_vote() fallback defeats hysteresis**
- **Location**: Line 545, `_majority_vote()` method, last line
- **Trigger**: When no shape achieves 65% majority in history
- **Current Code**: `return self._history[-1][0]`
- **Issue**: Returns raw latest detection, bypassing hysteresis mechanism

**Bug 2: Triangle angle sum uses wrong subset**
- **Location**: Line 691, Triangle scoring section
- **Trigger**: When classifying any contour with >3 vertices as potential triangle
- **Current Code**: `check_angles = sorted(angles)[:3]` (3 smallest angles)
- **Issue**: Takes 3 smallest angles instead of 3 largest; triangles have 3 large interior angles

**Bug 3: _confidence_ema persists across shape transitions**
- **Location**: Line 478-483, `detect_shape()` method
- **Trigger**: When stable shape changes from one shape to another
- **Current Code**: EMA continues accumulating without reset
- **Issue**: Old shape's confidence bleeds into new shape's confidence score

**Bug 4: Edge rejection too tight**
- **Location**: Line 456, edge margin check
- **Trigger**: When valid centered shapes are near frame edges
- **Current Code**: `edge_margin = 10` (fixed 10px)
- **Issue**: 10px margin rejects valid shapes on smaller resolutions or when shapes are reasonably positioned

**Bug 5: Angle check uses first 4 angles, not best 4**
- **Location**: Lines 721, 758, Square/Rectangle scoring
- **Trigger**: When contour has 5 vertices (common with noise)
- **Current Code**: `check_angles_4 = angles[:4]` (index order)
- **Issue**: Uses first 4 angles by index, not the 4 closest to 90°; misses 5th vertex angle

**Bug 6: Ambiguous zone (0.80–0.88) suppression inconsistent**
- **Location**: Lines 798-801, mutual suppression section
- **Trigger**: When aspect ratio is between 0.80 and 0.88
- **Current Code**: Symmetric 0.70 suppression for both Square and Rectangle
- **Issue**: Doesn't resolve ambiguity; needs tiebreaker using angle_std and extent

**Bug 7: History logs post-hysteresis shape, not raw detection**
- **Location**: Line 497, `detect_shape()` method
- **Trigger**: Every frame when confidence >= 0.40
- **Current Code**: `self._history.append((shape_name, smoothed_confidence))`
- **Issue**: Logs stable shape repeatedly after hysteresis, can't accumulate votes for new shape

**Bug 8: History size + threshold too conservative**
- **Location**: Lines 285, 540, initialization and majority vote
- **Trigger**: When attempting to switch from one shape to another
- **Current Code**: `_history_size = 25`, majority threshold `0.65`, hysteresis `8`
- **Issue**: Requires 17 frames majority + 8 consecutive = too slow to switch (0.83 seconds)

**Bug 9: Hu moments computed on raw contour, not smoothed**
- **Location**: Line 560, `_hu_moment_score()` call
- **Trigger**: Every contour classification
- **Current Code**: `self._hu_moment_score(contour, shape["name"])`
- **Issue**: Uses raw contour while all other features use smoothed contour

**Bug 10: Rectangle pts missing dtype**
- **Location**: Line 108, `_generate_reference_contour()` rectangle section
- **Trigger**: When generating reference contours at initialization
- **Current Code**: `pts = np.array([...])` (no dtype specified)
- **Issue**: Missing `dtype=np.int32`, breaks reference contour generation

**Bug 11: draw_detection parameter name misleading**
- **Location**: Line 873, `draw_detection()` method signature
- **Trigger**: When debugging or reading code
- **Current Code**: Parameter named `similarity: float`
- **Issue**: Receives confidence value, not similarity; misleading for debugging


### Formal Specification

```
FUNCTION isBugCondition(input)
  INPUT: input of type (method_name: str, frame_state: dict, contour: array)
  OUTPUT: boolean
  
  RETURN (
    // Bug 1: Majority vote fallback
    (input.method_name == "_majority_vote" AND 
     no_shape_has_majority(input.frame_state.history) AND
     fallback_returns_raw_detection())
    
    OR
    
    // Bug 2: Triangle angle sum
    (input.method_name == "_classify_contour" AND
     input.contour.vertices > 3 AND
     triangle_scoring_uses_smallest_angles())
    
    OR
    
    // Bug 3: EMA persistence
    (input.method_name == "detect_shape" AND
     input.frame_state.current_stable_shape != input.frame_state.previous_stable_shape AND
     confidence_ema_not_reset())
    
    OR
    
    // Bug 4: Edge rejection
    (input.method_name == "detect_shape" AND
     valid_shape_near_edge(input.contour, margin=10) AND
     shape_rejected())
    
    OR
    
    // Bug 5: Angle check order
    (input.method_name == "_classify_contour" AND
     input.contour.vertices == 5 AND
     angle_check_uses_index_order())
    
    OR
    
    // Bug 6: Ambiguous zone
    (input.method_name == "_classify_contour" AND
     0.80 < input.contour.aspect_ratio < 0.88 AND
     no_tiebreaker_applied())
    
    OR
    
    // Bug 7: History logging
    (input.method_name == "detect_shape" AND
     logs_post_hysteresis_shape())
    
    OR
    
    // Bug 8: Conservative thresholds
    (input.method_name == "detect_shape" AND
     history_size == 25 AND
     majority_threshold == 0.65 AND
     hysteresis_threshold == 8)
    
    OR
    
    // Bug 9: Hu moments input
    (input.method_name == "_hu_moment_score" AND
     uses_raw_contour_not_smoothed())
    
    OR
    
    // Bug 10: Rectangle dtype
    (input.method_name == "_generate_reference_contour" AND
     shape_name == "rectangle" AND
     pts_missing_dtype())
    
    OR
    
    // Bug 11: Parameter naming
    (input.method_name == "draw_detection" AND
     parameter_named_similarity_receives_confidence())
  )
END FUNCTION
```

### Examples

**Bug 1 Example:**
- **Input**: History = [(Circle, 0.5), (Square, 0.6), (Triangle, 0.4), (Circle, 0.5)]
- **Expected**: Return `self._current_stable_shape` (maintain stability)
- **Actual**: Returns "Circle" (latest raw detection), defeats hysteresis

**Bug 2 Example:**
- **Input**: Triangle with angles [45°, 60°, 75°, 120°, 60°] (5 vertices due to noise)
- **Expected**: Check largest 3 angles [120°, 75°, 60°] → sum = 255° (reject as triangle)
- **Actual**: Checks smallest 3 angles [45°, 60°, 60°] → sum = 165° (incorrectly accepts as triangle)

**Bug 3 Example:**
- **Input**: Stable shape changes from Circle (confidence 0.8) to Square
- **Expected**: Reset EMA, start fresh for Square
- **Actual**: Square inherits Circle's 0.8 EMA, artificially high confidence

**Bug 4 Example:**
- **Input**: 640x480 frame, valid square at x=5, y=100 (near left edge)
- **Expected**: Accept shape (5px from edge is reasonable)
- **Actual**: Rejects shape (edge_margin=10px too strict)

**Bug 5 Example:**
- **Input**: Square with 5 vertices [88°, 92°, 89°, 91°, 45°] (5th vertex is noise)
- **Expected**: Check 4 angles closest to 90° → [88°, 92°, 89°, 91°] → 4 right angles
- **Actual**: Checks first 4 by index → [88°, 92°, 89°, 91°] → works by luck, but fails if noise is earlier

**Bug 6 Example:**
- **Input**: Shape with aspect_ratio=0.85, angle_std=15, extent=0.82
- **Expected**: Use tiebreaker (high angle_std + low extent → Rectangle)
- **Actual**: Both suppressed equally at 0.70, no clear winner

**Bug 7 Example:**
- **Input**: Raw detection = Triangle, but hysteresis keeps current_stable_shape = Circle
- **Expected**: Log (Triangle, confidence) to accumulate votes for switch
- **Actual**: Logs (Circle, confidence), Triangle never accumulates votes

**Bug 8 Example:**
- **Input**: User switches from Circle to Square
- **Expected**: Switch within 0.5 seconds (15 frames)
- **Actual**: Requires 17/25 majority + 8 consecutive = 25 frames = 0.83 seconds

**Bug 9 Example:**
- **Input**: Noisy contour with jagged edges
- **Expected**: Compute Hu moments on smoothed contour (consistent with other features)
- **Actual**: Computes Hu moments on raw contour (inconsistent, lower match score)

**Bug 10 Example:**
- **Input**: Initialize ShapeDetector
- **Expected**: Rectangle reference contour generated successfully
- **Actual**: Rectangle pts array has wrong dtype, reference contour may be invalid

**Bug 11 Example:**
- **Input**: Debugging detection overlay
- **Expected**: Parameter clearly indicates it's confidence (0.0-1.0)
- **Actual**: Parameter named "similarity" suggests shape matching score


## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**
- Temporal stability mechanisms (hysteresis, EMA smoothing, history voting) must continue to prevent flickering
- CLAHE lighting normalization and 7 thresholding strategies must remain unchanged
- Bilateral filtering and contour smoothing must continue to reduce noise
- Background spam prevention (min_area, edge rejection, frame fill check) must continue to filter noise
- Multi-epsilon vertex counting approach must remain (only angle selection logic changes)
- Per-shape scoring architecture must remain (only specific score calculations change)
- Mutual suppression between confusable shapes must remain (only ambiguous zone handling changes)

**Scope:**
All inputs that do NOT trigger the specific bug conditions should be completely unaffected by these fixes. This includes:
- Frames with no valid shapes detected
- Shapes that are clearly distinguishable (high confidence, large margin)
- Normal operation of temporal smoothing when bugs are not triggered
- All other methods and features not mentioned in the bug list


## Hypothesized Root Cause

Based on the bug analysis, the root causes are:

1. **Bug 1 — Fallback Logic Error**: The fallback in `_majority_vote()` was designed to handle edge cases but incorrectly returns the raw latest detection instead of the current stable shape, completely bypassing the hysteresis mechanism.

2. **Bug 2 — Algorithm Misunderstanding**: Triangle interior angle validation uses `sorted(angles)[:3]` (smallest 3) instead of `sorted(angles)[-3:]` (largest 3). Triangles have 3 large interior angles (~60° each for equilateral), not 3 small angles.

3. **Bug 3 — Missing State Reset**: The EMA confidence smoothing was added for stability but lacks a reset mechanism when the stable shape changes, causing confidence values to bleed across shape transitions.

4. **Bug 4 — Fixed Threshold on Variable Input**: The 10px edge margin was hardcoded without considering different frame resolutions or shape sizes. A dynamic margin (5% of frame dimension) is more appropriate.

5. **Bug 5 — Index Order vs Quality Order**: The angle check uses `angles[:4]` (first 4 by index) instead of selecting the 4 angles closest to 90°. When a 5th vertex appears due to noise, the code may miss the noisy angle.

6. **Bug 6 — Incomplete Disambiguation**: The ambiguous zone (0.80-0.88 aspect ratio) applies symmetric suppression without a tiebreaker, leaving Square vs Rectangle unresolved when aspect ratio alone is insufficient.

7. **Bug 7 — Architectural Mismatch**: The history logs the post-hysteresis shape (after `shape_name` is modified by hysteresis logic), preventing the raw detection from accumulating votes needed to trigger a legitimate shape switch.

8. **Bug 8 — Over-Tuned for Stability**: The combination of large history (25 frames), high majority threshold (65%), and high hysteresis threshold (8 frames) was tuned to prevent flickering but makes legitimate shape switches too slow (0.83 seconds).

9. **Bug 9 — Inconsistent Feature Input**: All geometric features (circularity, solidity, aspect ratio, angles) use the smoothed contour, but Hu moment matching uses the raw contour, creating inconsistency in feature computation.

10. **Bug 10 — Missing Type Specification**: The rectangle reference contour generation omits `dtype=np.int32` in the numpy array creation, potentially causing type mismatches in OpenCV operations.

11. **Bug 11 — Misleading Naming**: The parameter is named `similarity` but receives a confidence value (0.0-1.0 from classification), not a similarity score (from shape matching). This confuses debugging and code maintenance.


## Correctness Properties

Property 1: Bug Condition - Majority Vote Fallback Stability

_For any_ detection history where no shape achieves the majority threshold, the fixed `_majority_vote()` function SHALL return `self._current_stable_shape` instead of the raw latest detection, maintaining hysteresis stability.

**Validates: Requirements 2.1, 2.3, 2.8**

Property 2: Bug Condition - Triangle Angle Sum Correctness

_For any_ contour with more than 3 vertices being classified as a potential triangle, the fixed triangle scoring SHALL use the 3 largest interior angles (not smallest) to validate the angle sum is approximately 180°.

**Validates: Requirements 2.10**

Property 3: Bug Condition - EMA Reset on Shape Transition

_For any_ frame where `self._current_stable_shape` changes from one shape to another, the fixed `detect_shape()` method SHALL reset `self._confidence_ema` to None, preventing confidence bleeding across shape transitions.

**Validates: Requirements 2.1, 2.7**

Property 4: Bug Condition - Dynamic Edge Margin

_For any_ frame with dimensions (w, h), the fixed edge rejection SHALL use a dynamic margin of `int(min(w, h) * 0.05)` (5% of smaller dimension) instead of fixed 10px, accepting valid shapes near edges on all resolutions.

**Validates: Requirements 2.9, 2.10, 2.11, 2.12**

Property 5: Bug Condition - Best Angle Selection

_For any_ contour with exactly 4 vertices, the fixed Square/Rectangle scoring SHALL use all 4 angles; for contours with 5+ vertices, it SHALL select the 4 angles closest to 90° (not first 4 by index).

**Validates: Requirements 2.11, 2.12, 2.15**

Property 6: Bug Condition - Ambiguous Zone Tiebreaker

_For any_ contour with aspect ratio between 0.80 and 0.88, the fixed mutual suppression SHALL apply a tiebreaker using angle_std and extent to resolve Square vs Rectangle ambiguity.

**Validates: Requirements 2.11, 2.12, 2.15**

Property 7: Bug Condition - Raw Detection History Logging

_For any_ frame where a shape is detected with confidence >= 0.40, the fixed `detect_shape()` method SHALL log the raw detection (before hysteresis modification) to history, allowing new shapes to accumulate votes.

**Validates: Requirements 2.1, 2.6, 3.1, 3.2**

Property 8: Bug Condition - Balanced Temporal Parameters

_For any_ detection sequence, the fixed temporal parameters SHALL use `_history_size = 15`, majority threshold `0.55`, and maintain `hysteresis_threshold = 8`, balancing stability (no flickering) with responsiveness (1-2 second shape switches).

**Validates: Requirements 2.1, 2.5, 2.8, 3.1, 3.2**

Property 9: Bug Condition - Consistent Hu Moment Input

_For any_ contour being classified, the fixed `_classify_contour()` method SHALL compute Hu moments on the smoothed contour (not raw), consistent with all other geometric features.

**Validates: Requirements 2.9, 2.10, 2.11, 2.12, 2.16**

Property 10: Bug Condition - Rectangle Reference Contour Dtype

_For any_ initialization of ShapeDetector, the fixed `_generate_reference_contour()` SHALL specify `dtype=np.int32` for rectangle points array, ensuring valid reference contour generation.

**Validates: Requirements 2.9, 2.10, 2.11, 2.12**

Property 11: Bug Condition - Clear Parameter Naming

_For any_ call to `draw_detection()`, the fixed method signature SHALL use parameter name `confidence` (not `similarity`) to clearly indicate it receives a classification confidence value (0.0-1.0).

**Validates: Requirements 2.18 (debugging clarity)**

Property 12: Preservation - Temporal Stability Mechanisms

_For any_ input that does NOT involve the specific bug conditions, the fixed code SHALL produce exactly the same temporal stability behavior as the current code, preserving hysteresis, EMA smoothing, and history voting.

**Validates: Requirements 3.1, 3.2, 3.9**

Property 13: Preservation - Detection Pipeline

_For any_ frame being processed, the fixed code SHALL use the same CLAHE normalization, 7 thresholding strategies, bilateral filtering, contour smoothing, and background spam prevention as the current code.

**Validates: Requirements 3.3, 3.4, 3.6, 3.7, 3.10, 3.11, 3.12, 3.13**

Property 14: Preservation - Scoring Architecture

_For any_ contour being classified, the fixed code SHALL use the same per-shape scoring architecture, multi-epsilon vertex counting, and mutual suppression approach as the current code (only specific calculations change).

**Validates: Requirements 3.5, 3.8, 3.14**


## Fix Implementation

### Changes Required

Assuming our root cause analysis is correct, the following changes are required in `modules/shape_matching/shape_detector.py`:

**File**: `modules/shape_matching/shape_detector.py`

### Priority 1 Fixes (Most Critical)

**Bug 10: Rectangle pts missing dtype** (Line 108)

**Current Code**:
```python
pts = np.array([
    [center[0] - width, center[1] - height],
    [center[0] + width, center[1] - height],
    [center[0] + width, center[1] + height],
    [center[0] - width, center[1] + height],
])
```

**Fixed Code**:
```python
pts = np.array([
    [center[0] - width, center[1] - height],
    [center[0] + width, center[1] - height],
    [center[0] + width, center[1] + height],
    [center[0] - width, center[1] + height],
], dtype=np.int32)
```

**Rationale**: Ensures rectangle reference contour is generated with correct integer type for OpenCV operations.

---

**Bug 4: Edge rejection too tight** (Line 456)

**Current Code**:
```python
edge_margin = 10  # pixels from edge
```

**Fixed Code**:
```python
edge_margin = int(min(w, h) * 0.05)  # 5% of smaller dimension
```

**Rationale**: Dynamic margin adapts to frame size, accepting valid shapes near edges on all resolutions.

---

**Bug 7: History logs post-hysteresis shape** (Line 497)

**Current Code**:
```python
# Hysteresis mechanism: require sustained evidence before switching
if shape_name and shape_name != "Unknown" and smoothed_confidence >= 0.40:
    if shape_name == self._current_stable_shape:
        # Same as current - reset candidate
        self._candidate_shape = None
        self._candidate_count = 0
    elif shape_name == self._candidate_shape:
        # Accumulate evidence for candidate
        self._candidate_count += 1
        if self._candidate_count >= self._hysteresis_threshold:
            # Enough evidence - switch to new shape
            self._current_stable_shape = self._candidate_shape
            self._candidate_shape = None
            self._candidate_count = 0
        else:
            # Not enough evidence yet - keep current stable shape
            shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
    else:
        # New candidate detected
        self._candidate_shape = shape_name
        self._candidate_count = 1
        # Keep current stable shape until candidate accumulates evidence
        shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
    
    # Add to history for additional smoothing
    self._history.append((shape_name, smoothed_confidence))
```

**Fixed Code**:
```python
# Save raw detection BEFORE hysteresis for history logging
raw_detection = shape_name

# Hysteresis mechanism: require sustained evidence before switching
if shape_name and shape_name != "Unknown" and smoothed_confidence >= 0.40:
    if shape_name == self._current_stable_shape:
        # Same as current - reset candidate
        self._candidate_shape = None
        self._candidate_count = 0
    elif shape_name == self._candidate_shape:
        # Accumulate evidence for candidate
        self._candidate_count += 1
        if self._candidate_count >= self._hysteresis_threshold:
            # Enough evidence - switch to new shape
            self._current_stable_shape = self._candidate_shape
            self._candidate_shape = None
            self._candidate_count = 0
        else:
            # Not enough evidence yet - keep current stable shape
            shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
    else:
        # New candidate detected
        self._candidate_shape = shape_name
        self._candidate_count = 1
        # Keep current stable shape until candidate accumulates evidence
        shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
    
    # Add RAW detection to history (before hysteresis modification)
    self._history.append((raw_detection, smoothed_confidence))
```

**Rationale**: Logs raw detection before hysteresis modifies it, allowing new shapes to accumulate votes for legitimate switches.

---

**Bug 1: _majority_vote() fallback defeats hysteresis** (Line 545)

**Current Code**:
```python
# Fallback to latest detection
return self._history[-1][0]
```

**Fixed Code**:
```python
# Fallback to current stable shape to maintain hysteresis
return self._current_stable_shape if self._current_stable_shape else self._history[-1][0]
```

**Rationale**: Returns stable shape when no majority exists, maintaining hysteresis stability instead of reverting to raw detection.


### Priority 2 Fixes (High Impact)

**Bug 9: Hu moments computed on raw contour** (Line 560)

**Current Code**:
```python
# ── Hu moment scores against all references ──
hu_scores: Dict[str, float] = {}
for shape in SHAPES:
    hu_scores[shape["name"]] = self._hu_moment_score(contour, shape["name"])
```

**Fixed Code**:
```python
# ── Hu moment scores against all references ──
hu_scores: Dict[str, float] = {}
for shape in SHAPES:
    hu_scores[shape["name"]] = self._hu_moment_score(smoothed, shape["name"])
```

**Rationale**: Uses smoothed contour for Hu moments, consistent with all other geometric features.

---

**Bug 2: Triangle angle sum uses wrong subset** (Line 691)

**Current Code**:
```python
if len(angles) >= 3:
    check_angles = sorted(angles)[:3] if len(angles) > 3 else angles
    angle_sum = sum(check_angles)
    if 160 < angle_sum < 200:
        tri_score += 0.18
    elif 150 < angle_sum < 210:
        tri_score += 0.08
```

**Fixed Code**:
```python
if len(angles) >= 3:
    check_angles = sorted(angles)[-3:] if len(angles) > 3 else angles
    angle_sum = sum(check_angles)
    if 160 < angle_sum < 200:
        tri_score += 0.18
    elif 150 < angle_sum < 210:
        tri_score += 0.08
```

**Rationale**: Uses 3 largest angles (not smallest) for triangle validation, matching triangle geometry.

---

**Bug 5: Angle check uses first 4 angles** (Lines 721, 758)

**Current Code (Square, Line 721)**:
```python
if len(angles) >= 4:
    check_angles_4 = angles[:4]
    right_angles = sum(1 for a in check_angles_4 if 80 <= a <= 100)
    sq_score += 0.18 * (right_angles / 4.0)
```

**Fixed Code (Square)**:
```python
if len(angles) >= 4:
    if len(angles) == 4:
        check_angles_4 = angles
    else:
        # Pick 4 angles closest to 90 degrees
        check_angles_4 = sorted(angles, key=lambda a: abs(a - 90))[:4]
    right_angles = sum(1 for a in check_angles_4 if 80 <= a <= 100)
    sq_score += 0.18 * (right_angles / 4.0)
```

**Current Code (Rectangle, Line 758)**:
```python
if len(angles) >= 4:
    check_angles_4r = angles[:4]
    right_angles = sum(1 for a in check_angles_4r if 80 <= a <= 100)
    rect_score += 0.18 * (right_angles / 4.0)
```

**Fixed Code (Rectangle)**:
```python
if len(angles) >= 4:
    if len(angles) == 4:
        check_angles_4r = angles
    else:
        # Pick 4 angles closest to 90 degrees
        check_angles_4r = sorted(angles, key=lambda a: abs(a - 90))[:4]
    right_angles = sum(1 for a in check_angles_4r if 80 <= a <= 100)
    rect_score += 0.18 * (right_angles / 4.0)
```

**Rationale**: Selects 4 best angles (closest to 90°) instead of first 4 by index, handling 5th vertex noise correctly.

---

**Bug 3: _confidence_ema persists across transitions** (Line 478-483)

**Current Code**:
```python
# Hysteresis mechanism: require sustained evidence before switching
if shape_name and shape_name != "Unknown" and smoothed_confidence >= 0.40:
    if shape_name == self._current_stable_shape:
        # Same as current - reset candidate
        self._candidate_shape = None
        self._candidate_count = 0
    elif shape_name == self._candidate_shape:
        # Accumulate evidence for candidate
        self._candidate_count += 1
        if self._candidate_count >= self._hysteresis_threshold:
            # Enough evidence - switch to new shape
            self._current_stable_shape = self._candidate_shape
            self._candidate_shape = None
            self._candidate_count = 0
```

**Fixed Code**:
```python
# Hysteresis mechanism: require sustained evidence before switching
if shape_name and shape_name != "Unknown" and smoothed_confidence >= 0.40:
    if shape_name == self._current_stable_shape:
        # Same as current - reset candidate
        self._candidate_shape = None
        self._candidate_count = 0
    elif shape_name == self._candidate_shape:
        # Accumulate evidence for candidate
        self._candidate_count += 1
        if self._candidate_count >= self._hysteresis_threshold:
            # Enough evidence - switch to new shape
            old_stable_shape = self._current_stable_shape
            self._current_stable_shape = self._candidate_shape
            self._candidate_shape = None
            self._candidate_count = 0
            # Reset EMA when stable shape changes
            if old_stable_shape != self._current_stable_shape:
                self._confidence_ema = None
```

**Rationale**: Resets EMA when stable shape changes, preventing confidence bleeding across shape transitions.


### Priority 3 Fixes (Tuning & Polish)

**Bug 8: History size + threshold too conservative** (Lines 285, 540)

**Current Code (Line 285)**:
```python
self._history_size = 25  # Increased from 10 to 25 (0.83 seconds at 30 FPS)
```

**Fixed Code**:
```python
self._history_size = 15  # Balanced: 0.5 seconds at 30 FPS
```

**Current Code (Line 540)**:
```python
if name_counts[best_shape] >= max(3, len(self._history) * 0.65):
    return best_shape
```

**Fixed Code**:
```python
if name_counts[best_shape] >= max(3, len(self._history) * 0.55):
    return best_shape
```

**Rationale**: Reduces history size to 15 frames and majority threshold to 55%, balancing stability with responsiveness (9/15 frames = 0.3 seconds + 8 frame hysteresis = ~0.5 seconds total).

---

**Bug 6: Ambiguous zone suppression inconsistent** (Lines 798-801)

**Current Code**:
```python
elif 0.80 < rot_aspect < 0.88:
    # Ambiguous zone (0.80-0.88) — suppress both slightly, let other features decide
    scores["Square"] *= 0.70
    scores["Rectangle"] *= 0.70
```

**Fixed Code**:
```python
elif 0.80 < rot_aspect < 0.88:
    # Ambiguous zone (0.80-0.88) — use tiebreaker
    # Lower angle_std + higher extent → Square (more regular)
    # Higher angle_std + lower extent → Rectangle (more elongated)
    if angle_std < 10 and extent > 0.82:
        # Regular shape → favor Square
        scores["Rectangle"] *= 0.50
    elif angle_std > 12 or extent < 0.78:
        # Irregular or elongated → favor Rectangle
        scores["Square"] *= 0.50
    else:
        # Still ambiguous → suppress both slightly
        scores["Square"] *= 0.70
        scores["Rectangle"] *= 0.70
```

**Rationale**: Adds tiebreaker using angle_std and extent to resolve Square vs Rectangle ambiguity in the 0.80-0.88 aspect ratio range.

---

**Bug 11: draw_detection parameter name misleading** (Line 873)

**Current Code**:
```python
def draw_detection(self, frame, contour, shape_name: str,
                   similarity: float):
    """Draw detection overlay on the frame."""
```

**Fixed Code**:
```python
def draw_detection(self, frame, contour, shape_name: str,
                   confidence: float):
    """Draw detection overlay on the frame.
    
    Args:
        frame: BGR image to draw on
        contour: Detected shape contour
        shape_name: Name of detected shape
        confidence: Classification confidence (0.0-1.0)
    """
```

**Also update usage in label (Line 890)**:

**Current Code**:
```python
label = f"{shape_name} ({similarity*100:.0f}%)"
```

**Fixed Code**:
```python
label = f"{shape_name} ({confidence*100:.0f}%)"
```

**Rationale**: Renames parameter from `similarity` to `confidence` for clarity, matching its actual purpose.


## Testing Strategy

### Validation Approach

The testing strategy follows a three-phase approach:

1. **Exploratory Bug Condition Checking**: Surface counterexamples that demonstrate each bug on UNFIXED code
2. **Fix Checking**: Verify that for all inputs where the bug condition holds, the fixed function produces expected behavior
3. **Preservation Checking**: Verify that for all inputs where the bug condition does NOT hold, the fixed function produces the same result as the original

### Exploratory Bug Condition Checking

**Goal**: Surface counterexamples that demonstrate each bug BEFORE implementing the fix. Confirm or refute the root cause analysis. If we refute, we will need to re-hypothesize.

**Test Plan**: Write unit tests that trigger each specific bug condition and assert the incorrect behavior occurs on UNFIXED code. This validates our bug analysis.

**Test Cases**:

1. **Bug 1 Test — Majority Vote Fallback**:
   - Create history with no majority: [(Circle, 0.5), (Square, 0.6), (Triangle, 0.4), (Circle, 0.5)]
   - Set `_current_stable_shape = "Square"`
   - Call `_majority_vote()`
   - **Expected on unfixed**: Returns "Circle" (latest detection)
   - **Expected on fixed**: Returns "Square" (stable shape)

2. **Bug 2 Test — Triangle Angle Sum**:
   - Create contour with 5 vertices having angles [45°, 60°, 75°, 120°, 60°]
   - Call `_classify_contour()`
   - **Expected on unfixed**: Triangle score gets bonus (uses smallest 3: 45+60+60=165)
   - **Expected on fixed**: Triangle score gets no bonus (uses largest 3: 120+75+60=255)

3. **Bug 3 Test — EMA Persistence**:
   - Detect Circle with confidence 0.8 for 10 frames (EMA stabilizes at ~0.8)
   - Switch to Square detection
   - **Expected on unfixed**: Square inherits EMA ~0.8
   - **Expected on fixed**: Square starts fresh EMA from new confidence

4. **Bug 4 Test — Edge Rejection**:
   - Create 640x480 frame with valid square at x=5, y=100
   - Call `detect_shape()`
   - **Expected on unfixed**: Shape rejected (edge_margin=10px)
   - **Expected on fixed**: Shape accepted (edge_margin=24px = 5% of 480)

5. **Bug 5 Test — Angle Check Order**:
   - Create square contour with 5 vertices: angles [88°, 92°, 89°, 91°, 45°]
   - Call `_classify_contour()`
   - **Expected on unfixed**: May use [88°, 92°, 89°, 91°] by luck, but fails if noise is earlier
   - **Expected on fixed**: Always uses 4 angles closest to 90°

6. **Bug 6 Test — Ambiguous Zone**:
   - Create contour with aspect_ratio=0.85, angle_std=15, extent=0.82
   - Call `_classify_contour()`
   - **Expected on unfixed**: Both Square and Rectangle suppressed equally at 0.70
   - **Expected on fixed**: Tiebreaker applied based on angle_std and extent

7. **Bug 7 Test — History Logging**:
   - Set `_current_stable_shape = "Circle"`
   - Detect Triangle with confidence 0.6
   - Hysteresis keeps shape as Circle (candidate_count < 8)
   - **Expected on unfixed**: History logs (Circle, 0.6)
   - **Expected on fixed**: History logs (Triangle, 0.6)

8. **Bug 8 Test — Conservative Thresholds**:
   - Measure time to switch from Circle to Square
   - **Expected on unfixed**: Requires 17/25 majority + 8 consecutive = ~0.83 seconds
   - **Expected on fixed**: Requires 9/15 majority + 8 consecutive = ~0.5 seconds

9. **Bug 9 Test — Hu Moments Input**:
   - Create noisy contour with jagged edges
   - Call `_classify_contour()`
   - **Expected on unfixed**: Hu moments computed on raw contour (lower match score)
   - **Expected on fixed**: Hu moments computed on smoothed contour (higher match score)

10. **Bug 10 Test — Rectangle Dtype**:
    - Initialize ShapeDetector
    - Check `reference_contours["Rectangle"]`
    - **Expected on unfixed**: May have wrong dtype or be invalid
    - **Expected on fixed**: Valid contour with int32 dtype

11. **Bug 11 Test — Parameter Naming**:
    - Inspect `draw_detection()` signature
    - **Expected on unfixed**: Parameter named `similarity`
    - **Expected on fixed**: Parameter named `confidence`

**Expected Counterexamples**:
- Bug 1: Fallback returns raw detection instead of stable shape
- Bug 2: Triangle scoring uses wrong angle subset
- Bug 3: EMA bleeds across shape transitions
- Bug 4: Valid shapes rejected near edges
- Bug 5: Angle check uses index order, not quality order
- Bug 6: Ambiguous zone has no tiebreaker
- Bug 7: History logs post-hysteresis shape
- Bug 8: Shape switches take too long
- Bug 9: Hu moments use raw contour
- Bug 10: Rectangle reference may be invalid
- Bug 11: Parameter name is misleading


### Fix Checking

**Goal**: Verify that for all inputs where the bug condition holds, the fixed function produces the expected behavior.

**Pseudocode:**
```
FOR ALL input WHERE isBugCondition(input) DO
  result := fixed_function(input)
  ASSERT expectedBehavior(result)
END FOR
```

**Test Plan**: After implementing fixes, run the same test cases from exploratory phase and verify they now pass with correct behavior.

**Test Cases**:
1. **Bug 1 Fix Check**: Verify fallback returns stable shape
2. **Bug 2 Fix Check**: Verify triangle uses largest 3 angles
3. **Bug 3 Fix Check**: Verify EMA resets on shape change
4. **Bug 4 Fix Check**: Verify dynamic edge margin accepts valid shapes
5. **Bug 5 Fix Check**: Verify angle check uses best 4 angles
6. **Bug 6 Fix Check**: Verify tiebreaker resolves ambiguous zone
7. **Bug 7 Fix Check**: Verify history logs raw detection
8. **Bug 8 Fix Check**: Verify faster shape switching (~0.5 seconds)
9. **Bug 9 Fix Check**: Verify Hu moments use smoothed contour
10. **Bug 10 Fix Check**: Verify rectangle reference has correct dtype
11. **Bug 11 Fix Check**: Verify parameter renamed to confidence

### Preservation Checking

**Goal**: Verify that for all inputs where the bug condition does NOT hold, the fixed function produces the same result as the original function.

**Pseudocode:**
```
FOR ALL input WHERE NOT isBugCondition(input) DO
  ASSERT original_function(input) = fixed_function(input)
END FOR
```

**Testing Approach**: Property-based testing is recommended for preservation checking because:
- It generates many test cases automatically across the input domain
- It catches edge cases that manual unit tests might miss
- It provides strong guarantees that behavior is unchanged for all non-buggy inputs

**Test Plan**: Observe behavior on UNFIXED code first for non-bug scenarios, then write property-based tests capturing that behavior.

**Test Cases**:

1. **Temporal Stability Preservation**:
   - Observe that hysteresis prevents flickering on unfixed code
   - Write property test: For any sequence of stable detections (same shape for 10+ frames), verify no flickering occurs
   - Verify fixed code maintains same stability

2. **Detection Pipeline Preservation**:
   - Observe that CLAHE, thresholding, filtering work correctly on unfixed code
   - Write property test: For any frame, verify same preprocessing steps are applied
   - Verify fixed code uses same pipeline

3. **Scoring Architecture Preservation**:
   - Observe that per-shape scoring, vertex counting, mutual suppression work on unfixed code
   - Write property test: For any clearly distinguishable shape (high confidence, large margin), verify same classification
   - Verify fixed code uses same architecture

4. **Background Spam Prevention Preservation**:
   - Observe that min_area, frame fill check, morphological cleanup work on unfixed code
   - Write property test: For any frame with noise/background, verify same filtering
   - Verify fixed code uses same prevention

5. **Shape Matching Preservation**:
   - Observe that `match_shape()` method works correctly on unfixed code
   - Write property test: For any detected shape and target shape, verify same similarity score
   - Verify fixed code produces same scores

### Unit Tests

- Test each bug fix in isolation with specific input cases
- Test edge cases for each fix (e.g., history size = 0, aspect ratio exactly 0.88)
- Test that fixes don't interfere with each other
- Test initialization and cleanup (e.g., EMA reset, history clearing)

### Property-Based Tests

- Generate random contours and verify classification consistency
- Generate random detection sequences and verify temporal stability
- Generate random frame sizes and verify dynamic edge margin scales correctly
- Generate random aspect ratios and verify Square vs Rectangle discrimination
- Test that all fixes maintain preservation requirements across many scenarios

### Integration Tests

- Test full detection pipeline with real camera frames
- Test shape switching scenarios (Circle → Square → Triangle → Rectangle)
- Test lighting variation scenarios (bright, dim, mixed, shadows)
- Test resolution variation scenarios (320x240, 640x480, 1280x720)
- Test edge case scenarios (shapes near edges, small shapes, large shapes)
- Test performance (verify no degradation in frame rate or latency)

