"""
SessionManager — Time-capped session tracker for all modules
==============================================================
Tracks elapsed time, enforces 10-minute session cap, and shows a
"Great job today!" exit screen when time expires. Returns the
assembled metrics dict.

Usage:
    from core.session_manager import SessionManager

    session = SessionManager(child_id="child_001", module_name="memory_game")

    # In game loop:
    if session.is_expired():
        return session.finish(extra_metrics)

    # Or when game ends naturally:
    metrics = session.finish({"score": 100, "accuracy": 0.85})
"""

import time
from typing import Dict, Any, Optional
import pygame


# Default session duration cap in seconds (10 minutes)
DEFAULT_MAX_DURATION = 600


class SessionManager:
    """Manages session timing, enforces duration caps, and collects metrics.

    Designed for under-7s: sessions are hard-capped at 10 minutes.
    When time expires, the module should show a gentle exit screen.
    """

    def __init__(
        self,
        child_id: str,
        module_name: str,
        max_duration: float = DEFAULT_MAX_DURATION,
    ):
        """Initialize a new session.

        Args:
            child_id: Unique child identifier.
            module_name: Name of the module (e.g., "memory_game").
            max_duration: Maximum session length in seconds (default 600 = 10min).
        """
        self.child_id = child_id
        self.module_name = module_name
        self.max_duration = max_duration

        self._start_time = time.time()
        self._end_time: Optional[float] = None
        self._paused = False
        self._pause_start: float = 0.0
        self._total_paused: float = 0.0

        # Metrics accumulator — modules add to this
        self._metrics: Dict[str, Any] = {}

        # Round tracking
        self._rounds_completed = 0
        self._correct_count = 0
        self._wrong_count = 0

    # ─── TIMING ────────────────────────────────────────────

    def elapsed(self) -> float:
        """Get elapsed session time in seconds (excluding pauses)."""
        if self._end_time:
            return self._end_time - self._start_time - self._total_paused

        now = time.time()
        paused = self._total_paused
        if self._paused:
            paused += now - self._pause_start
        return now - self._start_time - paused

    def remaining(self) -> float:
        """Get remaining time in seconds before session cap."""
        return max(0.0, self.max_duration - self.elapsed())

    def is_expired(self) -> bool:
        """Check if the session has exceeded its time cap."""
        return self.elapsed() >= self.max_duration

    def progress(self) -> float:
        """Get session progress as 0.0 to 1.0."""
        return min(1.0, self.elapsed() / self.max_duration)

    def pause(self) -> None:
        """Pause the session timer (e.g., during instruction screens)."""
        if not self._paused:
            self._paused = True
            self._pause_start = time.time()

    def resume(self) -> None:
        """Resume the session timer after a pause."""
        if self._paused:
            self._total_paused += time.time() - self._pause_start
            self._paused = False

    # ─── ROUND TRACKING ───────────────────────────────────

    def record_correct(self) -> None:
        """Record a correct answer/action."""
        self._correct_count += 1

    def record_wrong(self) -> None:
        """Record an incorrect answer/action (no penalty, just counting)."""
        self._wrong_count += 1

    def record_round(self) -> None:
        """Record completion of one round."""
        self._rounds_completed += 1

    def add_metric(self, key: str, value: Any) -> None:
        """Add a custom metric to the session."""
        self._metrics[key] = value

    # ─── FINISH ────────────────────────────────────────────

    def finish(self, extra_metrics: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Finalize the session and return the complete metrics dict.

        Args:
            extra_metrics: Additional module-specific metrics to include.

        Returns:
            Complete metrics dictionary ready for SessionLogger.log().
        """
        self._end_time = time.time()
        duration = self.elapsed()

        total_attempts = self._correct_count + self._wrong_count
        accuracy = (self._correct_count / total_attempts) if total_attempts > 0 else 0.0

        metrics = {
            "score": self._correct_count,
            "accuracy": round(accuracy, 3),
            "duration": round(duration, 2),
            "rounds_completed": self._rounds_completed,
            "correct": self._correct_count,
            "wrong": self._wrong_count,
            "time_expired": self.is_expired(),
        }

        # Merge custom metrics
        metrics.update(self._metrics)
        if extra_metrics:
            metrics.update(extra_metrics)

        return metrics

    # ─── EXIT SCREEN ──────────────────────────────────────

    def show_exit_screen(
        self,
        screen: pygame.Surface,
        fonts: Dict[str, pygame.font.Font],
        bg_color_top: tuple = (25, 25, 50),
        bg_color_bot: tuple = (50, 55, 95),
    ) -> None:
        """Show a child-friendly 'Great job today!' exit screen.

        Blocks until the child presses a key or 5 seconds pass.

        Args:
            screen: Pygame display surface.
            fonts: Dict of fonts with keys like 'huge', 'title', 'body'.
            bg_color_top: Top gradient color.
            bg_color_bot: Bottom gradient color.
        """
        w, h = screen.get_size()
        clock = pygame.time.Clock()

        # Build the exit surface once
        exit_surface = pygame.Surface((w, h))
        for y in range(h):
            t = y / h
            r = int(bg_color_top[0] * (1 - t) + bg_color_bot[0] * t)
            g = int(bg_color_top[1] * (1 - t) + bg_color_bot[1] * t)
            b = int(bg_color_top[2] * (1 - t) + bg_color_bot[2] * t)
            pygame.draw.line(exit_surface, (r, g, b), (0, y), (w, y))

        # Stars decoration
        import random
        stars = [(random.randint(0, w), random.randint(0, h // 2),
                  random.uniform(2, 5)) for _ in range(30)]

        # Announce
        try:
            from core.audio_manager import AudioManager
            audio = AudioManager.get_instance()
            audio.say_now("Great job today! See you next time!")
        except Exception:
            pass

        start = time.time()
        while time.time() - start < 5.0:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    return

            screen.blit(exit_surface, (0, 0))

            # Twinkling stars
            t = time.time()
            for sx, sy, sz in stars:
                alpha = int(128 + 127 * __import__('math').sin(t * 2 + sx))
                s = pygame.Surface((int(sz * 2), int(sz * 2)), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 255, 200, alpha), (int(sz), int(sz)), int(sz))
                screen.blit(s, (sx - int(sz), sy - int(sz)))

            # "Great Job Today!" text
            font_huge = fonts.get('huge', pygame.font.SysFont('Arial', 64, bold=True))
            title = font_huge.render("Great Job Today!", True, (255, 215, 80))
            title_rect = title.get_rect(center=(w // 2, h // 3))
            screen.blit(title, title_rect)

            # Stats summary
            font_body = fonts.get('body', pygame.font.SysFont('Arial', 28))
            duration = self.elapsed()
            mins = int(duration // 60)
            secs = int(duration % 60)

            stats_lines = [
                f"Time played: {mins}m {secs}s",
                f"Rounds: {self._rounds_completed}",
                f"Correct: {self._correct_count}",
            ]

            y_offset = h // 2
            for line in stats_lines:
                surf = font_body.render(line, True, (200, 210, 240))
                rect = surf.get_rect(center=(w // 2, y_offset))
                screen.blit(surf, rect)
                y_offset += 45

            # "Press any key" hint
            font_small = fonts.get('small', pygame.font.SysFont('Arial', 20))
            hint_alpha = int(128 + 127 * __import__('math').sin(t * 3))
            hint = font_small.render("Press any key...", True, (150, 160, 190))
            hint_rect = hint.get_rect(center=(w // 2, h - 60))
            screen.blit(hint, hint_rect)

            pygame.display.flip()
            clock.tick(30)

    # ─── TIME DISPLAY ─────────────────────────────────────

    def draw_timer(
        self,
        surface: pygame.Surface,
        pos: tuple = (0, 0),
        font: Optional[pygame.font.Font] = None,
        color: tuple = (200, 210, 240),
        show_bar: bool = True,
        bar_width: int = 120,
    ) -> None:
        """Draw remaining time indicator (bar for children, no numbers).

        Args:
            surface: Pygame surface to draw on.
            pos: (x, y) top-left position.
            font: Optional font for label.
            color: Text/bar color.
            show_bar: Show progress bar (recommended for under-7s).
            bar_width: Width of the progress bar.
        """
        x, y = pos
        remaining_pct = 1.0 - self.progress()

        if show_bar:
            bar_h = 12
            # Background
            pygame.draw.rect(surface, (60, 65, 100),
                           (x, y, bar_width, bar_h), border_radius=6)
            # Fill — green when >30%, amber when 10-30%, red-ish when <10%
            fill_w = int(bar_width * remaining_pct)
            if remaining_pct > 0.3:
                fill_color = (100, 210, 160)
            elif remaining_pct > 0.1:
                fill_color = (255, 200, 100)
            else:
                fill_color = (255, 140, 120)

            if fill_w > 0:
                pygame.draw.rect(surface, fill_color,
                               (x, y, fill_w, bar_h), border_radius=6)
            # Border
            pygame.draw.rect(surface, (100, 110, 150),
                           (x, y, bar_width, bar_h), 1, border_radius=6)
