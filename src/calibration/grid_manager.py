"""
GridManager — Grid Partitioning & Cell Detection
===================================================
Manages the answer grid overlay and maps impact coordinates to cell indices.

Usage:
    from src.calibration.grid_manager import GridManager
    grid = GridManager(rows=3, cols=3, width=640, height=480)
    cell = grid.get_cell(320, 240)  # → (1, 1)
"""

import cv2
import numpy as np
from typing import Tuple, Optional


class GridManager:
    """Manages grid overlay and maps coordinates to cells.

    Args:
        rows: Number of grid rows.
        cols: Number of grid columns.
        width: Grid width in pixels.
        height: Grid height in pixels.
        origin_x: Grid origin X offset.
        origin_y: Grid origin Y offset.
        tolerance: Boundary tolerance as fraction of cell size (0.0–0.5).
    """

    def __init__(
        self,
        rows: int = 3,
        cols: int = 3,
        width: int = 640,
        height: int = 480,
        origin_x: int = 0,
        origin_y: int = 0,
        tolerance: float = 0.1
    ):
        self.rows = rows
        self.cols = cols
        self.width = width
        self.height = height
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.tolerance = tolerance

        self.cell_w = width / cols
        self.cell_h = height / rows

    def get_cell(self, x: float, y: float) -> Optional[Tuple[int, int]]:
        """Map coordinate to grid cell.

        Args:
            x: X coordinate (relative to grid origin).
            y: Y coordinate (relative to grid origin).

        Returns:
            Tuple (row, col) or None if out of bounds.
        """
        # Adjust for grid origin
        rx = x - self.origin_x
        ry = y - self.origin_y

        # Check bounds
        if rx < 0 or rx >= self.width or ry < 0 or ry >= self.height:
            return None

        col = int(rx / self.cell_w)
        row = int(ry / self.cell_h)

        # Clamp to valid range
        col = max(0, min(col, self.cols - 1))
        row = max(0, min(row, self.rows - 1))

        return (row, col)

    def get_cell_id(self, row: int, col: int) -> int:
        """Convert (row, col) to linear cell ID."""
        return row * self.cols + col

    def get_cell_center(self, row: int, col: int) -> Tuple[int, int]:
        """Get pixel center of a cell."""
        cx = int(self.origin_x + col * self.cell_w + self.cell_w / 2)
        cy = int(self.origin_y + row * self.cell_h + self.cell_h / 2)
        return (cx, cy)

    def is_boundary_hit(self, x: float, y: float) -> bool:
        """Check if a point is near a cell boundary."""
        rx = (x - self.origin_x) % self.cell_w
        ry = (y - self.origin_y) % self.cell_h

        tol_x = self.cell_w * self.tolerance
        tol_y = self.cell_h * self.tolerance

        near_x = rx < tol_x or rx > (self.cell_w - tol_x)
        near_y = ry < tol_y or ry > (self.cell_h - tol_y)

        return near_x or near_y

    def get_nearest_cell(self, x: float, y: float) -> Tuple[int, int]:
        """Get nearest cell center (for boundary hits)."""
        min_dist = float('inf')
        nearest = (0, 0)

        for r in range(self.rows):
            for c in range(self.cols):
                cx, cy = self.get_cell_center(r, c)
                dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if dist < min_dist:
                    min_dist = dist
                    nearest = (r, c)

        return nearest

    def draw_grid(self, frame: np.ndarray,
                  color: Tuple[int, int, int] = (255, 255, 255),
                  thickness: int = 2,
                  show_labels: bool = True) -> np.ndarray:
        """Draw grid overlay on frame.

        Args:
            frame: Frame to draw on.
            color: Grid line color (BGR).
            thickness: Line thickness.
            show_labels: Show cell labels (A, B, C...).

        Returns:
            Frame with grid drawn.
        """
        output = frame.copy()

        # Draw vertical lines
        for c in range(self.cols + 1):
            x = int(self.origin_x + c * self.cell_w)
            cv2.line(output,
                     (x, self.origin_y),
                     (x, self.origin_y + self.height),
                     color, thickness)

        # Draw horizontal lines
        for r in range(self.rows + 1):
            y = int(self.origin_y + r * self.cell_h)
            cv2.line(output,
                     (self.origin_x, y),
                     (self.origin_x + self.width, y),
                     color, thickness)

        # Draw cell labels
        if show_labels:
            labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            idx = 0
            for r in range(self.rows):
                for c in range(self.cols):
                    if idx < len(labels):
                        cx, cy = self.get_cell_center(r, c)
                        cv2.putText(output, labels[idx],
                                    (cx - 10, cy + 10),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.8, color, 2)
                        idx += 1

        return output

    def highlight_cell(self, frame: np.ndarray, row: int, col: int,
                       color: Tuple[int, int, int] = (0, 255, 0),
                       alpha: float = 0.3) -> np.ndarray:
        """Highlight a specific cell with a semi-transparent overlay.

        Args:
            frame: Frame to draw on.
            row: Cell row.
            col: Cell column.
            color: Highlight color.
            alpha: Transparency (0=invisible, 1=opaque).

        Returns:
            Frame with cell highlighted.
        """
        output = frame.copy()
        overlay = frame.copy()

        x1 = int(self.origin_x + col * self.cell_w)
        y1 = int(self.origin_y + row * self.cell_h)
        x2 = int(x1 + self.cell_w)
        y2 = int(y1 + self.cell_h)

        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
        cv2.addWeighted(overlay, alpha, output, 1 - alpha, 0, output)

        return output

    def resize(self, rows: int, cols: int) -> None:
        """Resize the grid."""
        self.rows = rows
        self.cols = cols
        self.cell_w = self.width / cols
        self.cell_h = self.height / rows
