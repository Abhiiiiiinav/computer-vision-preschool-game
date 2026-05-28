"""
Diagnostic: Test shape & color detection accuracy with synthetic images.
Simulates real-world conditions (noise, rotation, partial occlusion).
"""
import cv2
import numpy as np
import math
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.shape_matching.shape_detector import ShapeDetector, _generate_reference_contour
from modules.shape_matching.color_detector import ColorDetector

def generate_shape_image(shape_name, size=480, noise_level=15, rotation_deg=0):
    """Generate a synthetic image of a shape with realistic noise."""
    img = np.ones((size, size, 3), dtype=np.uint8) * 200  # gray background
    center = (size // 2, size // 2)
    radius = size // 4
    color = (40, 40, 180)  # reddish shape
    
    name = shape_name.lower()
    pts = []
    
    if name == "circle":
        cv2.circle(img, center, radius, color, -1)
    elif name == "triangle":
        for i in range(3):
            angle = math.radians(i * 120 - 90 + rotation_deg)
            x = int(center[0] + radius * math.cos(angle))
            y = int(center[1] + radius * math.sin(angle))
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts)], color)
    elif name == "square":
        half = radius
        pts = [
            [center[0] - half, center[1] - half],
            [center[0] + half, center[1] - half],
            [center[0] + half, center[1] + half],
            [center[0] - half, center[1] + half],
        ]
        if rotation_deg != 0:
            pts = rotate_points(pts, center, rotation_deg)
        cv2.fillPoly(img, [np.array(pts)], color)
    elif name == "rectangle":
        w = int(radius * 1.4)
        h = int(radius * 0.7)
        pts = [
            [center[0] - w, center[1] - h],
            [center[0] + w, center[1] - h],
            [center[0] + w, center[1] + h],
            [center[0] - w, center[1] + h],
        ]
        if rotation_deg != 0:
            pts = rotate_points(pts, center, rotation_deg)
        cv2.fillPoly(img, [np.array(pts)], color)
    elif name == "pentagon":
        for i in range(5):
            angle = math.radians(i * 72 - 90 + rotation_deg)
            x = int(center[0] + radius * math.cos(angle))
            y = int(center[1] + radius * math.sin(angle))
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts)], color)
    elif name == "hexagon":
        for i in range(6):
            angle = math.radians(i * 60 - 90 + rotation_deg)
            x = int(center[0] + radius * math.cos(angle))
            y = int(center[1] + radius * math.sin(angle))
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts)], color)
    elif name == "star":
        for i in range(10):
            angle = math.radians(i * 36 - 90 + rotation_deg)
            r = radius if i % 2 == 0 else radius * 0.45
            x = int(center[0] + r * math.cos(angle))
            y = int(center[1] + r * math.sin(angle))
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts)], color)
    
    # Add Gaussian noise (simulates camera noise)
    if noise_level > 0:
        noise = np.random.normal(0, noise_level, img.shape).astype(np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    return img

def rotate_points(pts, center, angle_deg):
    angle_rad = math.radians(angle_deg)
    rotated = []
    for p in pts:
        x = p[0] - center[0]
        y = p[1] - center[1]
        xr = x * math.cos(angle_rad) - y * math.sin(angle_rad)
        yr = x * math.sin(angle_rad) + y * math.cos(angle_rad)
        rotated.append([int(xr + center[0]), int(yr + center[1])])
    return rotated

def generate_color_image(color_name, size=480):
    """Generate a synthetic colored image."""
    color_bgr = {
        "Red": (40, 40, 200),
        "Orange": (50, 140, 240),
        "Yellow": (50, 220, 240),
        "Green": (60, 170, 60),
        "Blue": (200, 130, 40),
        "Purple": (180, 60, 140),
        "Pink": (180, 140, 240),
    }
    bgr = color_bgr.get(color_name, (128, 128, 128))
    img = np.ones((size, size, 3), dtype=np.uint8) * 200
    # Draw a filled circle of the color in center
    cv2.circle(img, (size//2, size//2), size//4, bgr, -1)
    # Add slight noise
    noise = np.random.normal(0, 8, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    return img

# ── Test Shape Detection ──
print("=" * 60)
print("SHAPE DETECTION ACCURACY TEST")
print("=" * 60)

detector = ShapeDetector()
shapes = ["Circle", "Triangle", "Square", "Rectangle", "Pentagon", "Hexagon", "Star"]
rotations = [0, 15, 30, 45]
noise_levels = [0, 10, 20, 30]

total_tests = 0
total_correct = 0
per_shape_results = {}

for shape in shapes:
    correct = 0
    tested = 0
    misclassified_as = {}
    
    for rot in rotations:
        for noise in noise_levels:
            # Reset history for clean test
            detector._history.clear()
            
            img = generate_shape_image(shape, noise_level=noise, rotation_deg=rot)
            detected, contour, conf = detector.detect_shape(img)
            
            tested += 1
            total_tests += 1
            
            if detected == shape:
                correct += 1
                total_correct += 1
            else:
                det_name = detected or "None"
                misclassified_as[det_name] = misclassified_as.get(det_name, 0) + 1
    
    accuracy = correct / tested * 100
    per_shape_results[shape] = accuracy
    status = "OK" if accuracy >= 75 else "POOR"
    print(f"  {shape:12s}: {correct}/{tested} = {accuracy:5.1f}%  [{status}]", end="")
    if misclassified_as:
        top_misclass = sorted(misclassified_as.items(), key=lambda x: -x[1])[:3]
        misclass_str = ", ".join(f"{n}({c})" for n, c in top_misclass)
        print(f"  misclassified as: {misclass_str}")
    else:
        print()

overall_shape_acc = total_correct / total_tests * 100
print(f"\n  OVERALL SHAPE ACCURACY: {total_correct}/{total_tests} = {overall_shape_acc:.1f}%")

# ── Test Color Detection ──
print("\n" + "=" * 60)
print("COLOR DETECTION ACCURACY TEST")
print("=" * 60)

color_detector = ColorDetector(roi_fraction=0.45)
colors = ["Red", "Orange", "Yellow", "Green", "Blue", "Purple", "Pink"]

color_correct = 0
color_total = 0

for color in colors:
    color_detector.reset_history()
    img = generate_color_image(color)
    detected, conf, scores = color_detector.detect_color(img)
    
    color_total += 1
    match = detected == color
    if match:
        color_correct += 1
    
    status = "OK" if match else "MISS"
    print(f"  {color:10s} -> detected: {str(detected):10s}  conf: {conf:.2f}  [{status}]")
    if not match and scores:
        # Show top 3 scores
        top3 = sorted(scores.items(), key=lambda x: -x[1])[:3]
        print(f"             top scores: {', '.join(f'{n}={v:.3f}' for n, v in top3)}")

overall_color_acc = color_correct / color_total * 100
print(f"\n  OVERALL COLOR ACCURACY: {color_correct}/{color_total} = {overall_color_acc:.1f}%")

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)
