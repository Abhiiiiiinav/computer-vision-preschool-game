# Square vs Rectangle Discrimination Fix + Background Spam Prevention

## Issues Fixed

1. **Rectangle Spamming Before Starting**: Detector was picking up background/frame edges as rectangles
2. **Square vs Rectangle Confusion**: System was confusing squares and rectangles due to overlapping aspect ratio ranges

## Root Causes

### Issue 1: Background Detection
- **Cause**: Low minimum area threshold and no edge detection allowed background elements to be detected
- **Symptom**: "Rectangle" detection spam when no shape is present, especially from frame borders

### Issue 2: Square/Rectangle Confusion
- **Cause**: Overlapping aspect ratio scoring ranges (0.85-1.0 for both shapes)
- **Symptom**: Squares detected as rectangles and vice versa, especially in the 0.85-0.92 range

## Solutions Implemented

### 1. Background Spam Prevention

#### Increased Minimum Area Threshold
**Before:** 0.5% of frame area
**After:** 0.8% of frame area

```python
dynamic_min_area = max(self.min_area, int(frame_area * 0.008))  # Was 0.005
```

**Effect**: Filters out small background noise and frame border artifacts

#### Frame Edge Rejection
**New Check**: Reject contours within 10 pixels of frame edges

```python
x, y, cw, ch = cv2.boundingRect(largest)
edge_margin = 10
if (x < edge_margin or y < edge_margin or 
    x + cw > w - edge_margin or y + ch > h - edge_margin):
    continue  # Skip this contour
```

**Effect**: Prevents detection of frame borders and background elements at edges

#### Increased Confidence Threshold
**Before:** 0.30 minimum score
**After:** 0.40 minimum score

```python
if best_score < 0.40:  # Was 0.30
    return "Unknown", best_score
```

**Effect**: Rejects low-confidence detections that are likely background noise

### 2. Square vs Rectangle Discrimination

#### Clear Aspect Ratio Boundary at 0.88
- **Square zone**: 0.88 - 1.0 (aspect ratio)
- **Rectangle zone**: 0.0 - 0.88 (aspect ratio)
- **Ambiguous zone**: 0.80 - 0.88 (both suppressed, other features decide)

#### Strengthened Square Scoring
**Aspect Ratio Rewards:**
- 0.92 - 1.0: **+0.35** (increased from 0.28) — very square
- 0.88 - 0.92: **+0.15** (reduced from 0.12) — borderline square
- 0.85 - 0.88: **+0.05** (new) — barely square
- < 0.85: **no bonus** — not square

**Effect**: Squares must have aspect ratio ≥ 0.92 to get strong score

#### Strengthened Rectangle Scoring
**Aspect Ratio Rewards:**
- < 0.60: **+0.38** (increased from 0.32) — very elongated
- 0.60 - 0.70: **+0.28** (increased from 0.22) — clearly elongated
- 0.70 - 0.80: **+0.15** (increased from 0.10) — moderately elongated
- 0.80 - 0.88: **+0.05** (new) — barely elongated
- ≥ 0.88: **no bonus** — too square

**Effect**: Rectangles must have aspect ratio < 0.88 to get strong score

#### Enhanced Mutual Suppression
**Square Suppression (when elongated):**
- aspect < 0.70: **×0.15** (was 0.25) — strongly suppress
- aspect 0.70-0.80: **×0.30** (was graduated) — moderately suppress
- aspect 0.80-0.88: **×0.70** (new) — slightly suppress

**Rectangle Suppression (when square):**
- aspect ≥ 0.92: **×0.15** (was 0.25) — strongly suppress
- aspect 0.88-0.92: **×0.30** (was graduated) — moderately suppress
- aspect 0.80-0.88: **×0.70** (new) — slightly suppress

**Effect**: Creates clear decision boundary at 0.88 aspect ratio

## Aspect Ratio Decision Matrix

| Aspect Ratio | Shape Detected | Confidence |
|--------------|----------------|------------|
| 0.95 - 1.0   | **Square**     | High       |
| 0.92 - 0.95  | **Square**     | High       |
| 0.88 - 0.92  | **Square**     | Medium     |
| 0.80 - 0.88  | Ambiguous      | Low (both suppressed) |
| 0.70 - 0.80  | **Rectangle**  | Medium     |
| 0.60 - 0.70  | **Rectangle**  | High       |
| < 0.60       | **Rectangle**  | Very High  |

## Expected Behavior After Fix

### Before Fix (Buggy)
- ❌ "Rectangle" spam when no shape present
- ❌ Frame borders detected as rectangles
- ❌ Squares (0.90 aspect) detected as rectangles
- ❌ Rectangles (0.85 aspect) detected as squares
- ❌ Confusion in 0.85-0.92 range

### After Fix (Expected)
- ✅ "Unknown" when no shape present (no spam)
- ✅ Frame borders ignored
- ✅ Squares (0.90+ aspect) correctly detected as Square
- ✅ Rectangles (< 0.88 aspect) correctly detected as Rectangle
- ✅ Clear boundary at 0.88 aspect ratio
- ✅ Ambiguous shapes (0.80-0.88) have low confidence

## Testing Guidelines

### Test 1: Background Spam Prevention
1. Start shape matching game
2. Show empty background (no shape)
3. **Expected**: "Unknown" or no detection (not "Rectangle")
4. **Pass**: No shape spam before starting

### Test 2: Square Detection
1. Hold up a square (aspect ratio ~1.0)
2. **Expected**: Detected as "Square" with high confidence
3. **Pass**: Stable "Square" detection for 2-3 seconds

### Test 3: Rectangle Detection
1. Hold up a rectangle (aspect ratio ~0.6-0.7)
2. **Expected**: Detected as "Rectangle" with high confidence
3. **Pass**: Stable "Rectangle" detection for 2-3 seconds

### Test 4: Borderline Square (0.90 aspect)
1. Hold up a nearly-square rectangle (aspect ~0.90)
2. **Expected**: Detected as "Square" (above 0.88 threshold)
3. **Pass**: Consistent "Square" detection

### Test 5: Borderline Rectangle (0.85 aspect)
1. Hold up a slightly elongated rectangle (aspect ~0.85)
2. **Expected**: Detected as "Rectangle" (below 0.88 threshold)
3. **Pass**: Consistent "Rectangle" detection

### Test 6: Frame Edge Rejection
1. Place shape partially off-screen (touching frame edge)
2. **Expected**: Not detected or low confidence
3. **Pass**: No false positives from frame edges

## Technical Summary

### Changes Made

**File**: `modules/shape_matching/shape_detector.py`

1. **Line ~450**: Increased dynamic_min_area from 0.5% to 0.8% of frame
2. **Line ~470**: Added frame edge rejection (10px margin)
3. **Line ~620**: Strengthened square aspect ratio scoring (0.92+ gets +0.35)
4. **Line ~650**: Strengthened rectangle aspect ratio scoring (< 0.60 gets +0.38)
5. **Line ~680**: Enhanced mutual suppression with clear 0.88 boundary
6. **Line ~710**: Increased confidence threshold from 0.30 to 0.40

### Preserved Features

All existing stability improvements remain intact:
- ✓ History window: 25 frames
- ✓ Majority vote threshold: 65%
- ✓ Hysteresis: 8 consecutive frames
- ✓ Confidence EMA smoothing (α=0.3)
- ✓ Temporal consistency weighting (+15%)
- ✓ CLAHE lighting normalization (clipLimit=4.0, tileGridSize=6×6)
- ✓ Bilateral filtering (sigma=90)
- ✓ 7 thresholding strategies
- ✓ Multi-epsilon vertex counting

## Verification

- ✓ No syntax errors or diagnostics issues
- ✓ All stability features preserved
- ✓ Background spam prevention implemented
- ✓ Square vs Rectangle discrimination enhanced
- ✓ Clear aspect ratio boundary at 0.88

## Files Modified

- `modules/shape_matching/shape_detector.py` - Background prevention + Square/Rectangle discrimination

