"""
CalibrationManager — Homography & Coordinate Mapping
======================================================
Interactive calibration wizard and coordinate transformation
between camera pixel space and projection surface space.

Usage:
    from src.calibration.calibration_manager import CalibrationManager
    cal = CalibrationManager()
    cal.run_wizard(camera_frame)         # Interactive 4-point calibration
    proj_pt = cal.transform_point(cam_x, cam_y)  # Camera → Projection
"""

import cv2
import numpy as np
import os
from typing import Optional, Tuple, List


class CalibrationManager:
    """Manages camera-to-projection coordinate mapping via homography.

    Args:
        save_dir: Directory to save/load calibration data.
        num_points: Number of reference points for calibration (min 4).
    """

    def __init__(
        self,
        save_dir: str = "config",
        num_points: int = 4
    ):
        self.save_dir = save_dir
        self.num_points = max(4, num_points)

        # Homography matrix (3×3)
        self._homography: Optional[np.ndarray] = None
        self._inverse_homography: Optional[np.ndarray] = None

        # Reference points
        self._camera_points: List[Tuple[float, float]] = []
        self._projection_points: List[Tuple[float, float]] = []

        # Calibration quality
        self._reprojection_error: float = float('inf')
        self._is_calibrated: bool = False

        # File paths
        self._matrix_path = os.path.join(save_dir, "homography_matrix.npy")
        self._data_path = os.path.join(save_dir, "calibration_data.npz")

    # ──────────────────────────────────────────────────────
    # CALIBRATION WIZARD
    # ──────────────────────────────────────────────────────

    def run_wizard(
        self,
        frame: np.ndarray,
        projection_width: int = 800,
        projection_height: int = 600
    ) -> bool:
        """Run interactive calibration wizard.

        Displays the camera frame. User clicks on 4+ reference points
        in order (top-left, top-right, bottom-right, bottom-left of
        the projection surface).

        Args:
            frame: A camera frame showing the projection surface.
            projection_width: Width of the projection area in pixels.
            projection_height: Height of the projection area in pixels.

        Returns:
            True if calibration succeeded.
        """
        self._camera_points = []
        click_frame = frame.copy()

        # Define corresponding projection corners
        margin = 0
        self._projection_points = [
            (margin, margin),                                       # Top-left
            (projection_width - margin, margin),                    # Top-right
            (projection_width - margin, projection_height - margin),  # Bottom-right
            (margin, projection_height - margin),                   # Bottom-left
        ]

        corner_labels = ["TOP-LEFT", "TOP-RIGHT", "BOTTOM-RIGHT", "BOTTOM-LEFT"]
        point_idx = [0]

        def on_click(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN and point_idx[0] < self.num_points:
                self._camera_points.append((float(x), float(y)))
                # Draw marker
                cv2.circle(click_frame, (x, y), 8, (0, 0, 255), -1)
                cv2.circle(click_frame, (x, y), 12, (0, 255, 255), 2)
                label = corner_labels[point_idx[0]] if point_idx[0] < 4 else f"PT-{point_idx[0]+1}"
                cv2.putText(click_frame, label, (x + 15, y - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                point_idx[0] += 1
                print(f"[CAL] Point {point_idx[0]}/{self.num_points}: ({x}, {y}) → {label}")

        window_name = "Calibration Wizard — Click corners of projection area"
        cv2.namedWindow(window_name)
        cv2.setMouseCallback(window_name, on_click)

        print("\n" + "=" * 60)
        print("  📐 CALIBRATION WIZARD")
        print("  Click the 4 corners of the projection surface:")
        print("  1. Top-Left  2. Top-Right  3. Bottom-Right  4. Bottom-Left")
        print("  Press 'c' to compute | 'r' to reset | 'q' to cancel")
        print("=" * 60 + "\n")

        while True:
            # Draw instructions
            display = click_frame.copy()
            if point_idx[0] < self.num_points:
                label = corner_labels[point_idx[0]] if point_idx[0] < 4 else f"PT-{point_idx[0]+1}"
                cv2.putText(display, f"Click {label} ({point_idx[0]+1}/{self.num_points})",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            else:
                cv2.putText(display, "All points captured! Press 'c' to compute",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            cv2.imshow(window_name, display)

            key = cv2.waitKey(30) & 0xFF
            if key == ord('q'):
                cv2.destroyWindow(window_name)
                print("[CAL] Calibration cancelled.")
                return False
            elif key == ord('r'):
                self._camera_points = []
                point_idx[0] = 0
                click_frame = frame.copy()
                print("[CAL] Points reset. Click corners again.")
            elif key == ord('c') and len(self._camera_points) >= 4:
                cv2.destroyWindow(window_name)
                break

        # Compute homography
        success = self.compute_homography()
        if success:
            self.save()
            error = self.validate(frame.shape[1], frame.shape[0])
            print(f"[CAL] ✅ Calibration complete! Reprojection error: {error:.2f} px")
        else:
            print("[CAL] ❌ Calibration failed!")

        return success

    # ──────────────────────────────────────────────────────
    # HOMOGRAPHY COMPUTATION
    # ──────────────────────────────────────────────────────

    def compute_homography(self) -> bool:
        """Compute homography matrix from reference points.

        Returns:
            True if homography was computed successfully.
        """
        if len(self._camera_points) < 4 or len(self._projection_points) < 4:
            print("[CAL] Need at least 4 point pairs.")
            return False

        # Use first N points (match camera to projection)
        n = min(len(self._camera_points), len(self._projection_points))
        src = np.array(self._camera_points[:n], dtype=np.float32)
        dst = np.array(self._projection_points[:n], dtype=np.float32)

        # Compute homography
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)

        if H is None:
            print("[CAL] findHomography returned None — points may be colinear.")
            return False

        self._homography = H
        self._inverse_homography = np.linalg.inv(H)
        self._is_calibrated = True

        # Compute reprojection error
        self._reprojection_error = self._compute_error(src, dst, H)

        return True

    def set_manual_points(
        self,
        camera_points: List[Tuple[float, float]],
        projection_points: List[Tuple[float, float]]
    ) -> bool:
        """Set reference points manually (without wizard).

        Args:
            camera_points: List of (x, y) in camera pixel space.
            projection_points: Corresponding (x, y) in projection space.

        Returns:
            True if homography was computed successfully.
        """
        self._camera_points = list(camera_points)
        self._projection_points = list(projection_points)
        return self.compute_homography()

    # ──────────────────────────────────────────────────────
    # COORDINATE TRANSFORMATION
    # ──────────────────────────────────────────────────────

    def transform_point(self, x: float, y: float) -> Optional[Tuple[float, float]]:
        """Transform a camera pixel coordinate to projection space.

        Args:
            x: Camera pixel X coordinate.
            y: Camera pixel Y coordinate.

        Returns:
            Tuple (proj_x, proj_y) in projection space, or None if not calibrated.
        """
        if not self._is_calibrated or self._homography is None:
            return None

        pt = np.array([[[x, y]]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(pt, self._homography)
        px, py = transformed[0][0]
        return (float(px), float(py))

    def transform_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Transform multiple camera points to projection space.

        Args:
            points: List of (x, y) camera coordinates.

        Returns:
            List of (proj_x, proj_y) projection coordinates.
        """
        if not self._is_calibrated or self._homography is None:
            return []

        pts = np.array([[p] for p in points], dtype=np.float32)
        transformed = cv2.perspectiveTransform(pts, self._homography)
        return [(float(t[0][0]), float(t[0][1])) for t in transformed]

    def inverse_transform_point(self, px: float, py: float) -> Optional[Tuple[float, float]]:
        """Transform projection space coordinate back to camera space.

        Args:
            px: Projection X coordinate.
            py: Projection Y coordinate.

        Returns:
            Tuple (cam_x, cam_y) in camera space, or None if not calibrated.
        """
        if not self._is_calibrated or self._inverse_homography is None:
            return None

        pt = np.array([[[px, py]]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(pt, self._inverse_homography)
        cx, cy = transformed[0][0]
        return (float(cx), float(cy))

    # ──────────────────────────────────────────────────────
    # VALIDATION
    # ──────────────────────────────────────────────────────

    def validate(self, frame_width: int = 1280, frame_height: int = 720) -> float:
        """Validate calibration accuracy using reference points.

        Args:
            frame_width: Camera frame width.
            frame_height: Camera frame height.

        Returns:
            Mean reprojection error in pixels.
        """
        if not self._is_calibrated:
            return float('inf')

        n = min(len(self._camera_points), len(self._projection_points))
        src = np.array(self._camera_points[:n], dtype=np.float32)
        dst = np.array(self._projection_points[:n], dtype=np.float32)

        return self._compute_error(src, dst, self._homography)

    def _compute_error(
        self,
        src: np.ndarray,
        dst: np.ndarray,
        H: np.ndarray
    ) -> float:
        """Compute mean reprojection error."""
        src_pts = src.reshape(-1, 1, 2)
        projected = cv2.perspectiveTransform(src_pts, H)
        projected = projected.reshape(-1, 2)
        dst_check = dst.reshape(-1, 2)

        errors = np.sqrt(np.sum((projected - dst_check) ** 2, axis=1))
        return float(np.mean(errors))

    # ──────────────────────────────────────────────────────
    # SAVE / LOAD
    # ──────────────────────────────────────────────────────

    def save(self) -> str:
        """Save calibration data to disk.

        Returns:
            Path to saved calibration data file.
        """
        os.makedirs(self.save_dir, exist_ok=True)

        # Save homography matrix
        if self._homography is not None:
            np.save(self._matrix_path, self._homography)

        # Save full calibration data
        np.savez(
            self._data_path,
            homography=self._homography,
            inverse_homography=self._inverse_homography,
            camera_points=np.array(self._camera_points),
            projection_points=np.array(self._projection_points),
            reprojection_error=np.array([self._reprojection_error])
        )

        print(f"[CAL] Saved to {self._data_path}")
        return self._data_path

    def load(self) -> bool:
        """Load calibration data from disk.

        Returns:
            True if loaded successfully.
        """
        if not os.path.exists(self._data_path):
            # Try loading just the matrix
            if os.path.exists(self._matrix_path):
                self._homography = np.load(self._matrix_path)
                self._inverse_homography = np.linalg.inv(self._homography)
                self._is_calibrated = True
                print(f"[CAL] Loaded homography matrix from {self._matrix_path}")
                return True
            return False

        data = np.load(self._data_path, allow_pickle=True)
        self._homography = data['homography']
        self._inverse_homography = data['inverse_homography']
        self._camera_points = [tuple(p) for p in data['camera_points']]
        self._projection_points = [tuple(p) for p in data['projection_points']]
        self._reprojection_error = float(data['reprojection_error'][0])
        self._is_calibrated = True

        print(f"[CAL] Loaded calibration (error: {self._reprojection_error:.2f} px)")
        return True

    # ──────────────────────────────────────────────────────
    # PROPERTIES
    # ──────────────────────────────────────────────────────

    def is_calibrated(self) -> bool:
        """Check if calibration data is available."""
        return self._is_calibrated

    def get_homography(self) -> Optional[np.ndarray]:
        """Get the 3×3 homography matrix."""
        return self._homography.copy() if self._homography is not None else None

    def get_reprojection_error(self) -> float:
        """Get the mean reprojection error in pixels."""
        return self._reprojection_error

    def get_reference_points(self) -> dict:
        """Get the calibration reference points."""
        return {
            "camera": list(self._camera_points),
            "projection": list(self._projection_points)
        }

    def draw_calibration_overlay(
        self,
        frame: np.ndarray,
        show_grid: bool = True
    ) -> np.ndarray:
        """Draw calibration visualization on a frame.

        Shows reference points and optionally the transformed grid.

        Args:
            frame: Camera frame to draw on.
            show_grid: Whether to draw a projected grid overlay.

        Returns:
            Frame with calibration overlay drawn.
        """
        output = frame.copy()

        # Draw camera reference points
        for i, pt in enumerate(self._camera_points):
            x, y = int(pt[0]), int(pt[1])
            cv2.circle(output, (x, y), 8, (0, 0, 255), -1)
            cv2.circle(output, (x, y), 12, (0, 255, 255), 2)
            cv2.putText(output, f"P{i+1}", (x + 15, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        # Draw connecting polygon
        if len(self._camera_points) >= 4:
            pts = np.array([(int(p[0]), int(p[1])) for p in self._camera_points[:4]])
            cv2.polylines(output, [pts], True, (0, 255, 0), 2)

        # Draw projected grid (inverse transform grid lines back to camera space)
        if show_grid and self._is_calibrated and len(self._projection_points) >= 4:
            proj_w = max(p[0] for p in self._projection_points)
            proj_h = max(p[1] for p in self._projection_points)

            # Draw 3×3 grid lines
            for i in range(1, 3):
                # Vertical lines
                frac = i / 3
                top = self.inverse_transform_point(frac * proj_w, 0)
                bot = self.inverse_transform_point(frac * proj_w, proj_h)
                if top and bot:
                    cv2.line(output, (int(top[0]), int(top[1])),
                             (int(bot[0]), int(bot[1])), (255, 255, 0), 1)

                # Horizontal lines
                left = self.inverse_transform_point(0, frac * proj_h)
                right = self.inverse_transform_point(proj_w, frac * proj_h)
                if left and right:
                    cv2.line(output, (int(left[0]), int(left[1])),
                             (int(right[0]), int(right[1])), (255, 255, 0), 1)

        # Error text
        if self._is_calibrated:
            cv2.putText(output, f"Error: {self._reprojection_error:.2f}px",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        return output
