"""
Unit Tests — GridManager
========================
Tests grid partitioning, cell mapping, boundary detection, and highlighting.
"""
import sys
import os
import pytest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from calibration.grid_manager import GridManager


class TestGridManagerBasic:
    """Basic grid operations."""

    def setup_method(self):
        self.grid = GridManager(rows=3, cols=3, width=600, height=300)

    def test_cell_sizes(self):
        assert self.grid.cell_w == 200.0
        assert self.grid.cell_h == 100.0

    def test_center_cell(self):
        """Point in middle should map to center cell (1, 1)."""
        cell = self.grid.get_cell(300, 150)
        assert cell == (1, 1)

    def test_top_left_cell(self):
        """Point at (50, 30) should be in cell (0, 0)."""
        cell = self.grid.get_cell(50, 30)
        assert cell == (0, 0)

    def test_bottom_right_cell(self):
        """Point at (550, 270) should be in cell (2, 2)."""
        cell = self.grid.get_cell(550, 270)
        assert cell == (2, 2)

    def test_out_of_bounds_negative(self):
        """Negative coordinates should return None."""
        assert self.grid.get_cell(-10, 100) is None

    def test_out_of_bounds_overflow(self):
        """Coordinates beyond grid should return None."""
        assert self.grid.get_cell(700, 100) is None

    def test_exact_boundary(self):
        """Point at exact cell boundary should return a valid cell."""
        cell = self.grid.get_cell(200, 100)
        assert cell is not None


class TestGridCellOperations:
    """Cell ID and center calculations."""

    def setup_method(self):
        self.grid = GridManager(rows=3, cols=3, width=300, height=300)

    def test_cell_id_linear(self):
        """Cell (0,0)=0, (0,1)=1, (1,0)=3, (2,2)=8."""
        assert self.grid.get_cell_id(0, 0) == 0
        assert self.grid.get_cell_id(0, 1) == 1
        assert self.grid.get_cell_id(1, 0) == 3
        assert self.grid.get_cell_id(2, 2) == 8

    def test_cell_center(self):
        """Center of cell (1,1) in a 300x300, 3x3 grid."""
        cx, cy = self.grid.get_cell_center(1, 1)
        assert cx == 150  # 0 + 1*100 + 50
        assert cy == 150

    def test_cell_center_origin_offset(self):
        """Grid with origin offset."""
        grid = GridManager(rows=2, cols=2, width=200, height=200,
                           origin_x=50, origin_y=50)
        cx, cy = grid.get_cell_center(0, 0)
        assert cx == 100  # 50 + 0*100 + 50
        assert cy == 100


class TestGridBoundaryDetection:
    """Boundary hit detection."""

    def setup_method(self):
        self.grid = GridManager(rows=3, cols=3, width=300, height=300,
                                tolerance=0.1)

    def test_center_is_not_boundary(self):
        """Center of a cell should not be a boundary hit."""
        assert self.grid.is_boundary_hit(150, 150) is False

    def test_boundary_hit_near_line(self):
        """Point very close to a grid line should be a boundary hit."""
        # Cell boundary at x=100, so x=98 is within 10% of 100px cell
        assert self.grid.is_boundary_hit(98, 150) is True

    def test_nearest_cell(self):
        """Nearest cell to exact grid center should be (1,1)."""
        nearest = self.grid.get_nearest_cell(150, 150)
        assert nearest == (1, 1)


class TestGridDrawing:
    """Drawing operations shouldn't crash."""

    def test_draw_grid(self):
        grid = GridManager(rows=3, cols=3, width=300, height=300)
        frame = np.zeros((300, 300, 3), dtype=np.uint8)
        result = grid.draw_grid(frame)
        assert result.shape == (300, 300, 3)

    def test_highlight_cell(self):
        grid = GridManager(rows=3, cols=3, width=300, height=300)
        frame = np.zeros((300, 300, 3), dtype=np.uint8)
        result = grid.highlight_cell(frame, 1, 1, color=(0, 255, 0), alpha=0.5)
        assert result.shape == (300, 300, 3)
        # Highlighted area should have non-zero pixels
        assert np.any(result > 0)

    def test_resize(self):
        grid = GridManager(rows=3, cols=3, width=300, height=300)
        grid.resize(4, 4)
        assert grid.rows == 4
        assert grid.cols == 4
        assert grid.cell_w == 75.0
