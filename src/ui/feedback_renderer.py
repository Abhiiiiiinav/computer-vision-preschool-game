"""
FeedbackRenderer — Visual Feedback & UI Drawing
==================================================
Renders game UI elements: questions, options, score HUD, feedback highlights,
progress bars, and child-friendly animations.

Usage:
    from src.ui.feedback_renderer import FeedbackRenderer
    renderer = FeedbackRenderer(width=800, height=600)
    frame = renderer.draw_question(frame, question_data)
    frame = renderer.draw_feedback(frame, is_correct, cell)
"""

import cv2
import time
import math
import numpy as np
from typing import Optional, Tuple, Dict, List, Any


class FeedbackRenderer:
    """Renders all game UI elements with child-friendly styling.

    Args:
        width: Display width in pixels.
        height: Display height in pixels.
        font_scale: Base font scale multiplier.
    """

    # Color palette (BGR)
    COLORS = {
        "bg_dark":      (40, 40, 40),
        "bg_medium":    (60, 60, 60),
        "text_white":   (255, 255, 255),
        "text_light":   (200, 200, 200),
        "text_dim":     (150, 150, 150),
        "correct":      (0, 220, 0),
        "incorrect":    (0, 0, 220),
        "accent_cyan":  (255, 255, 0),
        "accent_yellow": (0, 255, 255),
        "streak_gold":  (0, 215, 255),
        "progress_fill": (255, 165, 0),
        "progress_bg":  (80, 80, 80),
        "border":       (200, 200, 200),
    }

    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        font_scale: float = 1.0
    ):
        self.width = width
        self.height = height
        self.font_scale = font_scale

        # Animation state
        self._feedback_start: float = 0.0
        self._feedback_active: bool = False
        self._feedback_correct: bool = False
        self._pulse_phase: float = 0.0

    # ──────────────────────────────────────────────────────
    # BACKGROUND & CANVAS
    # ──────────────────────────────────────────────────────

    def create_canvas(self) -> np.ndarray:
        """Create a blank dark canvas."""
        canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        canvas[:] = self.COLORS["bg_dark"]
        return canvas

    def draw_gradient_bg(self, frame: np.ndarray) -> np.ndarray:
        """Draw a subtle gradient background."""
        output = frame.copy()
        for y in range(self.height):
            frac = y / self.height
            r = int(25 + 20 * frac)
            g = int(25 + 15 * frac)
            b = int(35 + 25 * frac)
            output[y, :] = (b, g, r)
        return output

    # ──────────────────────────────────────────────────────
    # HEADER / HUD
    # ──────────────────────────────────────────────────────

    def draw_hud(
        self,
        frame: np.ndarray,
        question_num: int,
        total_questions: int,
        score: int,
        streak: int = 0,
        difficulty: str = "medium"
    ) -> np.ndarray:
        """Draw the top HUD bar with score, progress, streak.

        Args:
            frame: Frame to draw on.
            question_num: Current question number.
            total_questions: Total questions in session.
            score: Current score.
            streak: Current streak count.
            difficulty: Difficulty level.

        Returns:
            Frame with HUD drawn.
        """
        output = frame.copy()

        # HUD background bar
        cv2.rectangle(output, (0, 0), (self.width, 55), self.COLORS["bg_medium"], -1)
        cv2.line(output, (0, 55), (self.width, 55), self.COLORS["border"], 1)

        # Question counter
        s = self.font_scale
        cv2.putText(output, f"Q{question_num}/{total_questions}",
                    (15, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * s,
                    self.COLORS["text_light"], 2)

        # Score
        cv2.putText(output, f"Score: {score}",
                    (self.width // 2 - 60, 38), cv2.FONT_HERSHEY_SIMPLEX,
                    0.9 * s, self.COLORS["correct"], 2)

        # Streak
        if streak > 1:
            # Animated streak with pulsing
            pulse = 1.0 + 0.15 * math.sin(time.monotonic() * 6)
            streak_scale = 0.8 * s * pulse
            cv2.putText(output, f"🔥 {streak}x Streak!",
                        (self.width - 220, 38), cv2.FONT_HERSHEY_SIMPLEX,
                        streak_scale, self.COLORS["streak_gold"], 2)

        # Difficulty badge
        diff_colors = {
            "easy": (0, 200, 0), "medium": (0, 200, 255), "hard": (0, 0, 200)
        }
        badge_color = diff_colors.get(difficulty, (200, 200, 200))
        cv2.putText(output, difficulty.upper(),
                    (self.width - 100, 20), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5 * s, badge_color, 2)

        # Progress bar
        bar_x, bar_y = 15, 50
        bar_w = self.width - 30
        bar_h = 4
        progress = question_num / total_questions if total_questions > 0 else 0
        cv2.rectangle(output, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h),
                      self.COLORS["progress_bg"], -1)
        fill_w = int(bar_w * progress)
        if fill_w > 0:
            cv2.rectangle(output, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h),
                          self.COLORS["progress_fill"], -1)

        return output

    # ──────────────────────────────────────────────────────
    # QUESTION DISPLAY
    # ──────────────────────────────────────────────────────

    def draw_question(
        self,
        frame: np.ndarray,
        question_text: str,
        y_offset: int = 100
    ) -> np.ndarray:
        """Draw the question text with word wrapping.

        Args:
            frame: Frame to draw on.
            question_text: Question string.
            y_offset: Y position for question text.

        Returns:
            Frame with question drawn.
        """
        output = frame.copy()
        s = self.font_scale

        # Word wrap long questions
        max_chars = int(45 / s)
        lines = self._wrap_text(question_text, max_chars)

        for i, line in enumerate(lines):
            y = y_offset + i * 35
            cv2.putText(output, line, (30, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.85 * s,
                        self.COLORS["text_white"], 2)

        return output

    def draw_options_in_grid(
        self,
        frame: np.ndarray,
        options: List[Dict[str, Any]],
        cell_mapping: Dict[int, int],
        grid_manager,
    ) -> np.ndarray:
        """Draw answer options inside grid cells.

        Args:
            frame: Frame to draw on.
            options: List of option dicts with "text" and optional "color" keys.
            cell_mapping: Dict mapping cell_id → option_index.
            grid_manager: GridManager instance for cell positions.

        Returns:
            Frame with options drawn.
        """
        output = frame.copy()
        s = self.font_scale

        for cell_id, opt_idx in cell_mapping.items():
            if opt_idx < len(options):
                row = cell_id // grid_manager.cols
                col = cell_id % grid_manager.cols
                cx, cy = grid_manager.get_cell_center(row, col)
                option = options[opt_idx]
                text = option.get("text", "?")

                # Draw color circle for color-type questions
                if "color" in option:
                    bgr = tuple(option["color"])
                    cv2.circle(output, (cx, cy - 18), 22, bgr, -1)
                    cv2.circle(output, (cx, cy - 18), 23, (255, 255, 255), 2)

                # Draw option text centered
                text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX,
                                            0.65 * s, 2)[0]
                tx = cx - text_size[0] // 2
                ty = cy + 25
                cv2.putText(output, text, (tx, ty),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65 * s,
                            self.COLORS["text_white"], 2)

        return output

    # ──────────────────────────────────────────────────────
    # FEEDBACK ANIMATIONS
    # ──────────────────────────────────────────────────────

    def draw_feedback(
        self,
        frame: np.ndarray,
        is_correct: bool,
        cell: Tuple[int, int],
        correct_cell: Optional[Tuple[int, int]],
        grid_manager,
        points_earned: int = 0
    ) -> np.ndarray:
        """Draw answer feedback with animated highlighting.

        Args:
            frame: Frame to draw on.
            is_correct: Whether the answer was correct.
            cell: The (row, col) cell that was selected.
            correct_cell: The (row, col) of correct answer (shown if wrong).
            grid_manager: GridManager instance.
            points_earned: Points earned (for correct answers).

        Returns:
            Frame with feedback drawn.
        """
        output = frame.copy()

        # Pulsing alpha animation
        elapsed = time.monotonic() - self._feedback_start
        pulse = 0.3 + 0.15 * math.sin(elapsed * 8)

        if is_correct:
            # Green highlight on selected cell
            output = grid_manager.highlight_cell(
                output, cell[0], cell[1],
                color=self.COLORS["correct"], alpha=pulse
            )
            # Points popup
            cx, cy = grid_manager.get_cell_center(cell[0], cell[1])
            float_y = int(cy - 40 - elapsed * 30)  # Float upward
            cv2.putText(output, f"+{points_earned}",
                        (cx - 20, max(float_y, 60)),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0 * self.font_scale,
                        self.COLORS["correct"], 3)

            # Celebration text
            cv2.putText(output, "Correct!",
                        (self.width // 2 - 80, self.height - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0 * self.font_scale,
                        self.COLORS["correct"], 3)
        else:
            # Red highlight on selected cell
            output = grid_manager.highlight_cell(
                output, cell[0], cell[1],
                color=self.COLORS["incorrect"], alpha=pulse
            )
            # Green glow on correct cell
            if correct_cell and correct_cell != cell:
                output = grid_manager.highlight_cell(
                    output, correct_cell[0], correct_cell[1],
                    color=self.COLORS["correct"], alpha=0.35
                )

            # Encouragement text
            cv2.putText(output, "Try again next time!",
                        (self.width // 2 - 150, self.height - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8 * self.font_scale,
                        self.COLORS["accent_yellow"], 2)

        return output

    def start_feedback(self, is_correct: bool) -> None:
        """Start a feedback animation."""
        self._feedback_start = time.monotonic()
        self._feedback_active = True
        self._feedback_correct = is_correct

    def is_feedback_active(self, duration: float = 2.0) -> bool:
        """Check if feedback animation is still playing."""
        if not self._feedback_active:
            return False
        if time.monotonic() - self._feedback_start > duration:
            self._feedback_active = False
            return False
        return True

    # ──────────────────────────────────────────────────────
    # GAME OVER SCREEN
    # ──────────────────────────────────────────────────────

    def draw_game_over(
        self,
        frame: np.ndarray,
        stats: Dict[str, Any]
    ) -> np.ndarray:
        """Draw the Game Over screen with stats.

        Args:
            frame: Frame to draw on.
            stats: Dict from ScoreManager.get_stats().

        Returns:
            Frame with game over screen.
        """
        output = self.draw_gradient_bg(frame)
        s = self.font_scale

        # Title with bounce animation
        bounce = int(5 * math.sin(time.monotonic() * 4))
        cv2.putText(output, "GAME OVER!",
                    (self.width // 2 - 160, 90 + bounce),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.8 * s,
                    self.COLORS["accent_yellow"], 3)

        # Stats box
        box_x, box_y = self.width // 2 - 180, 130
        box_w, box_h = 360, 260
        overlay = output.copy()
        cv2.rectangle(overlay, (box_x, box_y),
                      (box_x + box_w, box_y + box_h),
                      self.COLORS["bg_medium"], -1)
        cv2.addWeighted(overlay, 0.7, output, 0.3, 0, output)
        cv2.rectangle(output, (box_x, box_y),
                      (box_x + box_w, box_y + box_h),
                      self.COLORS["border"], 2)

        # Stats lines
        stats_lines = [
            (f"Score: {stats.get('score', 0)}", self.COLORS["correct"]),
            (f"Correct: {stats.get('correct', 0)}/{stats.get('total', 0)}", self.COLORS["text_white"]),
            (f"Accuracy: {stats.get('accuracy', 0)}%", self.COLORS["text_white"]),
            (f"Best Streak: {stats.get('max_streak', 0)}", self.COLORS["streak_gold"]),
            (f"Avg Time: {stats.get('avg_answer_time', 0):.1f}s", self.COLORS["text_light"]),
            (f"Duration: {stats.get('session_duration', 0):.0f}s", self.COLORS["text_dim"]),
        ]

        for i, (text, color) in enumerate(stats_lines):
            y = box_y + 40 + i * 36
            cv2.putText(output, text, (box_x + 30, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75 * s, color, 2)

        # Restart hint
        cv2.putText(output, "Press 'r' to restart | 'q' to quit",
                    (self.width // 2 - 220, self.height - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65 * s,
                    self.COLORS["text_dim"], 2)

        return output

    # ──────────────────────────────────────────────────────
    # READY SCREEN
    # ──────────────────────────────────────────────────────

    def draw_ready_screen(
        self,
        frame: np.ndarray,
        category: str = "all",
        difficulty: str = "medium",
        total_questions: int = 10
    ) -> np.ndarray:
        """Draw a 'Get Ready' screen before game starts."""
        output = self.draw_gradient_bg(frame)
        s = self.font_scale

        cv2.putText(output, "GET READY!",
                    (self.width // 2 - 150, self.height // 2 - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5 * s,
                    self.COLORS["accent_yellow"], 3)

        cv2.putText(output, f"Category: {category.capitalize()}",
                    (self.width // 2 - 120, self.height // 2 + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8 * s,
                    self.COLORS["text_white"], 2)

        cv2.putText(output, f"Difficulty: {difficulty.capitalize()} | {total_questions} Questions",
                    (self.width // 2 - 200, self.height // 2 + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7 * s,
                    self.COLORS["text_light"], 2)

        # Pulsing "Press SPACE to start"
        pulse = 0.6 + 0.4 * math.sin(time.monotonic() * 3)
        alpha = int(255 * pulse)
        cv2.putText(output, "Press SPACE to start",
                    (self.width // 2 - 150, self.height // 2 + 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7 * s,
                    (alpha, alpha, alpha), 2)

        return output

    # ──────────────────────────────────────────────────────
    # PAUSE OVERLAY
    # ──────────────────────────────────────────────────────

    def draw_pause_overlay(self, frame: np.ndarray) -> np.ndarray:
        """Draw a semi-transparent pause overlay."""
        output = frame.copy()
        overlay = np.zeros_like(frame)
        overlay[:] = (0, 0, 0)
        cv2.addWeighted(overlay, 0.5, output, 0.5, 0, output)

        cv2.putText(output, "PAUSED",
                    (self.width // 2 - 100, self.height // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5 * self.font_scale,
                    self.COLORS["accent_yellow"], 3)
        cv2.putText(output, "Press 'p' to resume",
                    (self.width // 2 - 130, self.height // 2 + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7 * self.font_scale,
                    self.COLORS["text_dim"], 2)

        return output

    # ──────────────────────────────────────────────────────
    # UTILITIES
    # ──────────────────────────────────────────────────────

    @staticmethod
    def _wrap_text(text: str, max_chars: int) -> List[str]:
        """Wrap text into lines of max_chars."""
        words = text.split()
        lines = []
        current = ""
        for word in words:
            if len(current) + len(word) + 1 <= max_chars:
                current = current + " " + word if current else word
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines if lines else [text]
