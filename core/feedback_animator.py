"""
FeedbackAnimator — Child-friendly visual feedback for all modules
==================================================================
Two methods only: correct() and nudge(). No red. No buzzer.
Every module calls these for feedback instead of custom animations.

Usage:
    from core.feedback_animator import FeedbackAnimator
    feedback = FeedbackAnimator()

    # In game logic:
    feedback.correct(pos)    # green glow + sparkles
    feedback.nudge(pos)      # gentle wobble + soft message

    # In game loop:
    feedback.update(dt)
    feedback.draw(screen)
"""

import math
import time
import random
from typing import List, Tuple, Optional
import pygame


class _Particle:
    """A single sparkle particle for celebration effects."""

    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(80, 200)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 60  # slight upward bias
        self.life = random.uniform(0.5, 1.2)
        self.max_life = self.life
        self.size = random.uniform(3, 7)
        self.color = color

    def update(self, dt: float) -> bool:
        """Update particle. Returns False when dead."""
        self.life -= dt
        if self.life <= 0:
            return False
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 120 * dt  # gravity
        return True

    def draw(self, surface: pygame.Surface) -> None:
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        size = max(1, int(self.size * (self.life / self.max_life)))
        s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
        surface.blit(s, (int(self.x) - size, int(self.y) - size))


class _FeedbackEffect:
    """A single feedback animation (glow or wobble)."""

    TYPE_CORRECT = "correct"
    TYPE_NUDGE = "nudge"

    # Correct effect colors — warm greens and golds
    CORRECT_COLORS = [
        (100, 220, 150),  # mint
        (180, 230, 100),  # lime
        (255, 215, 80),   # gold
        (130, 255, 180),  # light green
    ]

    # Nudge colors — soft warm tones
    NUDGE_COLOR = (255, 200, 100)  # warm amber

    def __init__(self, effect_type: str, pos: Tuple[int, int], message: str = ""):
        self.type = effect_type
        self.x, self.y = pos
        self.message = message
        self.elapsed = 0.0
        self.finished = False
        self.particles: List[_Particle] = []

        if effect_type == self.TYPE_CORRECT:
            self.duration = 1.5
            # Spawn celebration particles
            for _ in range(20):
                color = random.choice(self.CORRECT_COLORS)
                self.particles.append(_Particle(self.x, self.y, color))
        else:
            self.duration = 1.2

    def update(self, dt: float) -> None:
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.finished = True

        # Update particles
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface: pygame.Surface) -> None:
        t = self.elapsed / self.duration
        if t >= 1.0:
            return

        if self.type == self.TYPE_CORRECT:
            self._draw_correct(surface, t)
        else:
            self._draw_nudge(surface, t)

    def _draw_correct(self, surface: pygame.Surface, t: float) -> None:
        """Draw expanding green glow + sparkle particles + message."""
        # Expanding glow ring
        alpha = int(180 * (1 - t))
        radius = int(30 + 80 * t)
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (100, 220, 150, alpha), (radius, radius), radius)
        # Inner brighter circle
        inner_r = max(1, int(radius * 0.5))
        pygame.draw.circle(glow, (180, 255, 200, alpha // 2), (radius, radius), inner_r)
        surface.blit(glow, (self.x - radius, self.y - radius))

        # Star burst at center (first 0.3s)
        if t < 0.3:
            star_alpha = int(255 * (1 - t / 0.3))
            star_size = int(15 + 20 * (t / 0.3))
            star = pygame.Surface((star_size * 2, star_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(star, (255, 255, 200, star_alpha),
                             (star_size, star_size), star_size)
            surface.blit(star, (self.x - star_size, self.y - star_size))

        # Particles
        for p in self.particles:
            p.draw(surface)

        # Message
        if self.message and t < 0.8:
            msg_alpha = int(255 * min(1.0, (1 - t) * 2))
            try:
                font = pygame.font.SysFont("Arial", 32, bold=True)
                msg_surf = font.render(self.message, True, (100, 220, 150))
                # Apply alpha
                alpha_surf = pygame.Surface(msg_surf.get_size(), pygame.SRCALPHA)
                alpha_surf.fill((255, 255, 255, msg_alpha))
                msg_surf = msg_surf.copy()
                msg_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                msg_rect = msg_surf.get_rect(center=(self.x, self.y - 50 - 20 * t))
                surface.blit(msg_surf, msg_rect)
            except Exception:
                pass

    def _draw_nudge(self, surface: pygame.Surface, t: float) -> None:
        """Draw gentle wobble + warm amber glow + encouragement message."""
        # Soft amber pulse
        alpha = int(100 * (1 - t))
        radius = int(25 + 30 * math.sin(t * math.pi))
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 200, 100, alpha), (radius, radius), radius)
        # Wobble offset
        wobble_x = int(8 * math.sin(t * 12) * (1 - t))
        surface.blit(glow, (self.x - radius + wobble_x, self.y - radius))

        # Encouragement message
        if self.message and t < 0.7:
            msg_alpha = int(255 * min(1.0, (1 - t) * 2.5))
            try:
                font = pygame.font.SysFont("Arial", 28, bold=True)
                msg_surf = font.render(self.message, True, (255, 210, 120))
                alpha_surf = pygame.Surface(msg_surf.get_size(), pygame.SRCALPHA)
                alpha_surf.fill((255, 255, 255, msg_alpha))
                msg_surf = msg_surf.copy()
                msg_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                msg_rect = msg_surf.get_rect(center=(self.x + wobble_x, self.y - 45 - 15 * t))
                surface.blit(msg_surf, msg_rect)
            except Exception:
                pass


# Encouragement phrases — no negativity, just warmth
_CORRECT_MESSAGES = [
    "Great job!",
    "You did it!",
    "Wonderful!",
    "Amazing!",
    "Super star!",
    "Well done!",
    "Fantastic!",
    "Yay!",
]

_NUDGE_MESSAGES = [
    "Almost! Try again!",
    "Hmm, try again!",
    "So close!",
    "You can do it!",
    "Let's try once more!",
    "Good try!",
    "Keep going!",
    "One more try!",
]


class FeedbackAnimator:
    """Manages child-friendly visual feedback animations.

    Only two types of feedback exist:
    - correct(): celebratory green glow + sparkles + encouraging words
    - nudge(): gentle wobble + warm amber glow + supportive words

    No red. No buzzers. No penalty animations.
    """

    def __init__(self):
        self._effects: List[_FeedbackEffect] = []
        self._audio = None

    def _get_audio(self):
        """Lazy-load AudioManager to avoid circular imports."""
        if self._audio is None:
            try:
                from core.audio_manager import AudioManager
                self._audio = AudioManager.get_instance()
            except Exception:
                self._audio = False  # Mark as unavailable
        return self._audio if self._audio is not False else None

    def correct(self, pos: Tuple[int, int], message: str = "") -> None:
        """Play a celebratory animation at the given position.

        Args:
            pos: (x, y) center of the animation
            message: Optional custom message. Random encouragement if empty.
        """
        if not message:
            message = random.choice(_CORRECT_MESSAGES)

        self._effects.append(_FeedbackEffect(
            _FeedbackEffect.TYPE_CORRECT, pos, message
        ))

        # Narrate the encouragement
        audio = self._get_audio()
        if audio:
            audio.say_now(message)

    def nudge(self, pos: Tuple[int, int], message: str = "") -> None:
        """Play a gentle 'try again' animation at the given position.

        Args:
            pos: (x, y) center of the animation
            message: Optional custom message. Random encouragement if empty.
        """
        if not message:
            message = random.choice(_NUDGE_MESSAGES)

        self._effects.append(_FeedbackEffect(
            _FeedbackEffect.TYPE_NUDGE, pos, message
        ))

        # Narrate the encouragement
        audio = self._get_audio()
        if audio:
            audio.say_now(message)

    def update(self, dt: float) -> None:
        """Update all active animations. Call once per frame.

        Args:
            dt: Delta time in seconds since last frame.
        """
        for effect in self._effects:
            effect.update(dt)
        # Remove finished effects
        self._effects = [e for e in self._effects if not e.finished]

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all active animations onto the surface. Call once per frame.

        Args:
            surface: The Pygame surface to draw on.
        """
        for effect in self._effects:
            effect.draw(surface)

    @property
    def active(self) -> bool:
        """True if any animations are currently playing."""
        return len(self._effects) > 0

    def clear(self) -> None:
        """Remove all active animations immediately."""
        self._effects.clear()
