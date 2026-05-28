"""
Empathy Training Module — Story Rescue Emotion Game
=====================================================
Children read scenarios and identify the correct emotion.
Features animated character feedback and progressive difficulty.

Usage:
    from modules.empathy_training.empathy_game import run
    metrics = run(child_id="child_001")
"""

import pygame
import sys
import os
import json
import math
import time
import random
from typing import Optional, Dict, List, Tuple

# Path to external JSON data
DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "assets", "data"
)


def _load_scenarios_from_json():
    """Load scenarios from JSON file, falling back to hardcoded SCENARIOS."""
    filepath = os.path.join(DATA_DIR, "empathy_scenarios.json")
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data and len(data) > 0:
                return [(item["story"], item["correct_emotion"], item["explanation"]) for item in data]
    except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
        print(f"[Empathy] Warning: Could not load JSON data: {e}")
    return list(SCENARIOS)

# ─── SCENARIO DATA ─────────────────────────────────────────
# Each scenario: (story_text, correct_emotion, explanation)
SCENARIOS = [
    ("A friend gives you a birthday present!", "Happy", "Getting a gift makes us feel happy and thankful!"),
    ("Your favourite toy breaks.", "Sad", "It's okay to feel sad when we lose something we love."),
    ("Someone takes your crayon without asking.", "Angry", "It's normal to feel angry, but we can use words to solve it."),
    ("You hear a loud thunder outside.", "Scared", "Thunder can be scary, but you're safe inside!"),
    ("Your friend shares their snack with you.", "Happy", "Sharing makes everyone feel happy!"),
    ("You can't find your pet anywhere.", "Worried", "Feeling worried means you care a lot."),
    ("You see a classmate sitting alone at lunch.", "Sad", "They might feel lonely. Maybe you could sit with them!"),
    ("It's your first day at a new school.", "Nervous", "Being nervous is normal. You'll make new friends soon!"),
    ("Your drawing wins the class art contest!", "Proud", "You worked hard and did a great job!"),
    ("A friend says something mean to you.", "Hurt", "Mean words can hurt. It's good to talk about your feelings."),
    ("You're about to go on a rollercoaster!", "Excited", "Exciting things can make your tummy feel funny!"),
    ("You see a spider on your desk.", "Scared", "Many people are scared of spiders. That's okay!"),
    ("Your mum surprises you with your favourite meal.", "Happy", "Surprises from people we love make us feel so happy!"),
    ("You accidentally spill paint on someone's work.", "Sorry", "Saying sorry and helping fix it is the right thing to do."),
    ("Your friend is crying because they fell down.", "Caring", "When friends are hurt, we feel caring and want to help."),
]

# Emotion options with colors and simple face description
EMOTIONS = {
    "Happy":    {"color": (255, 220, 50),  "face": "happy", "eyes": "^_^"},
    "Sad":      {"color": (100, 150, 230), "face": "sad", "eyes": "v_v"},
    "Angry":    {"color": (230, 80, 80),   "face": "angry", "eyes": ">_<"},
    "Scared":   {"color": (180, 130, 255), "face": "scared", "eyes": "O_O"},
    "Worried":  {"color": (255, 180, 80),  "face": "worried", "eyes": "~_~"},
    "Nervous":  {"color": (200, 180, 255), "face": "nervous", "eyes": "._.'"},
    "Proud":    {"color": (255, 200, 100), "face": "proud", "eyes": "^v^"},
    "Hurt":     {"color": (200, 120, 150), "face": "hurt", "eyes": "T_T"},
    "Excited":  {"color": (255, 150, 100), "face": "excited", "eyes": "*_*"},
    "Sorry":    {"color": (180, 200, 220), "face": "sorry", "eyes": "._." },
    "Caring":   {"color": (255, 150, 180), "face": "caring", "eyes": "<3"},
}


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 60

    BG_TOP = (30, 25, 50)
    BG_BOT = (55, 45, 85)

    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (200, 190, 230)
    TEXT_MUTED = (140, 130, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (40, 35, 65)
    CARD_BG = (65, 55, 100)
    CARD_HOVER = (85, 75, 130)
    CARD_BORDER = (110, 100, 160)
    CARD_RADIUS = 16

    STORY_BG = (50, 45, 80)

    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


class EmpathyGame:
    """Story Rescue Empathy Training Game."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Game data
        self.scenarios = _load_scenarios_from_json()
        random.shuffle(self.scenarios)
        self.current_index = 0
        self.current_scenario = None
        self.current_options: List[str] = []
        self.option_rects: List[pygame.Rect] = []

        # Feedback
        self.feedback_correct = False
        self.feedback_timer = 0.0
        self.selected_option = -1
        self.correct_option = -1

        # Stats
        self.score = 0
        self.correct_count = 0
        self.total_answered = 0
        self.streak = 0
        self.start_time = 0.0

        # Hover
        self.hovered_option = -1

        # CV-based hand tracking answer detector
        self.cv_detector = None
        self.cv_available = False
        self._cv_select_cooldown = 0.0  # prevent rapid re-selection

    def _init_pygame(self):
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("😊 Empathy Training")
        self.clock = pygame.time.Clock()

        family = None
        for f in Theme.FONT_FAMILIES:
            try:
                test = pygame.font.SysFont(f, 20)
                if test:
                    family = f
                    break
            except Exception:
                continue

        self.fonts = {
            "title": pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 26),
            "body": pygame.font.SysFont(family, 22),
            "small": pygame.font.SysFont(family, 18),
            "emoji": pygame.font.SysFont(family, 52),
            "hud": pygame.font.SysFont(family, 22),
            "huge": pygame.font.SysFont(family, 56, bold=True),
            "story": pygame.font.SysFont(family, 28),
            "button": pygame.font.SysFont(family, 24, bold=True),
            "explain": pygame.font.SysFont(family, 20),
        }

        # Initialize CV-based hand tracking
        self._init_cv_detector()

    def _init_cv_detector(self):
        """Initialize the CV hand tracking answer detector."""
        try:
            from core.cv_answer_detector import CVAnswerDetector
            self.cv_detector = CVAnswerDetector(
                game_width=Theme.WIDTH,
                game_height=Theme.HEIGHT,
                show_camera_window=True,
                camera_window_name="Empathy Training - Hand Tracking",
            )
            self.cv_available = self.cv_detector.start()
            if self.cv_available:
                print("[Empathy] CV hand tracking enabled — point and pinch to answer!")
            else:
                print("[Empathy] CV not available, using mouse/click mode")
        except ImportError:
            print("[Empathy] CVAnswerDetector not found, using mouse/click mode")
            self.cv_available = False

    def _stop_cv_detector(self):
        """Stop the CV detector and release camera."""
        if self.cv_detector is not None:
            self.cv_detector.stop()
            self.cv_detector = None
            self.cv_available = False

    @staticmethod
    def _draw_emotion_face(surface, cx, cy, radius, emotion_name, color):
        """Draw a simple emotion face using Pygame primitives."""
        # Face circle
        pygame.draw.circle(surface, color, (cx, cy), radius)
        pygame.draw.circle(surface, (255, 255, 255), (cx, cy), radius, 2)

        # Eye positions
        eye_y = cy - radius // 4
        left_eye_x = cx - radius // 3
        right_eye_x = cx + radius // 3
        eye_r = max(3, radius // 8)
        mouth_y = cy + radius // 3

        dark = (40, 30, 30)

        if emotion_name == "Happy" or emotion_name == "Excited":
            # Happy eyes (small filled circles)
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # Smile arc
            smile_rect = pygame.Rect(cx - radius // 2, mouth_y - radius // 4, radius, radius // 2)
            pygame.draw.arc(surface, dark, smile_rect, 3.14, 6.28, 2)
        elif emotion_name == "Sad" or emotion_name == "Hurt":
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # Frown arc
            frown_rect = pygame.Rect(cx - radius // 2, mouth_y, radius, radius // 2)
            pygame.draw.arc(surface, dark, frown_rect, 0, 3.14, 2)
        elif emotion_name == "Angry":
            # Angled eyebrows
            pygame.draw.line(surface, dark, (left_eye_x - 5, eye_y - 8), (left_eye_x + 5, eye_y - 3), 2)
            pygame.draw.line(surface, dark, (right_eye_x + 5, eye_y - 8), (right_eye_x - 5, eye_y - 3), 2)
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # Straight mouth
            pygame.draw.line(surface, dark, (cx - radius // 3, mouth_y), (cx + radius // 3, mouth_y), 2)
        elif emotion_name == "Scared":
            # Big round eyes
            pygame.draw.circle(surface, (255, 255, 255), (left_eye_x, eye_y), eye_r + 3)
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, (255, 255, 255), (right_eye_x, eye_y), eye_r + 3)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # O mouth
            pygame.draw.circle(surface, dark, (cx, mouth_y), radius // 5, 2)
        elif emotion_name == "Worried":
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # Wavy mouth
            points = [(cx - radius // 3, mouth_y), (cx - radius // 6, mouth_y + 4),
                      (cx, mouth_y - 2), (cx + radius // 6, mouth_y + 4), (cx + radius // 3, mouth_y)]
            pygame.draw.lines(surface, dark, False, points, 2)
        elif emotion_name == "Caring":
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            # Heart-shaped smile
            smile_rect = pygame.Rect(cx - radius // 2, mouth_y - radius // 4, radius, radius // 2)
            pygame.draw.arc(surface, (255, 100, 120), smile_rect, 3.14, 6.28, 2)
        else:
            # Default neutral face
            pygame.draw.circle(surface, dark, (left_eye_x, eye_y), eye_r)
            pygame.draw.circle(surface, dark, (right_eye_x, eye_y), eye_r)
            pygame.draw.line(surface, dark, (cx - radius // 4, mouth_y), (cx + radius // 4, mouth_y), 2)

    def _load_scenario(self):
        """Load the next scenario."""
        if self.current_index >= len(self.scenarios):
            self.state = self.STATE_GAME_OVER
            return

        story, correct, explanation = self.scenarios[self.current_index]
        self.current_scenario = {
            "story": story,
            "correct": correct,
            "explanation": explanation,
        }

        # Pick 3 wrong emotions + correct one
        all_emotions = list(EMOTIONS.keys())
        wrong = [e for e in all_emotions if e != correct]
        random.shuffle(wrong)
        options = wrong[:3] + [correct]
        random.shuffle(options)
        self.current_options = options

        # Find correct option index
        self.correct_option = options.index(correct)
        self.selected_option = -1
        self.hovered_option = -1

        # Compute option card rectangles
        self._compute_option_rects()

    def _compute_option_rects(self):
        """Compute rectangles for emotion option cards."""
        num = len(self.current_options)
        card_w = 200
        card_h = 160
        gap = 20
        total_w = num * card_w + (num - 1) * gap
        start_x = (Theme.WIDTH - total_w) // 2
        y = 530

        self.option_rects = []
        for i in range(num):
            x = start_x + i * (card_w + gap)
            self.option_rects.append(pygame.Rect(x, y, card_w, card_h))

    def _handle_click(self, pos: Tuple[int, int]):
        if self.state == self.STATE_READY:
            self.state = self.STATE_PLAYING
            self.start_time = time.time()
            self._load_scenario()
            return

        if self.state == self.STATE_GAME_OVER:
            self.running = False
            return

        if self.state == self.STATE_FEEDBACK:
            return

        if self.state != self.STATE_PLAYING:
            return

        for i, rect in enumerate(self.option_rects):
            if rect.collidepoint(pos):
                self.selected_option = i
                self.total_answered += 1

                if i == self.correct_option:
                    self.feedback_correct = True
                    self.correct_count += 1
                    self.streak += 1
                    self.score += 10 + (self.streak - 1) * 3
                else:
                    self.feedback_correct = False
                    self.streak = 0

                self.state = self.STATE_FEEDBACK
                self.feedback_timer = time.time()
                break

    def _update(self, dt: float):
        if self.state == self.STATE_FEEDBACK:
            if time.time() - self.feedback_timer > 3.0:
                self.current_index += 1
                self._load_scenario()
                if self.state != self.STATE_GAME_OVER:
                    self.state = self.STATE_PLAYING

    def _draw_background(self):
        if not hasattr(self, '_bg_cache'):
            self._bg_cache = pygame.Surface((Theme.WIDTH, Theme.HEIGHT))
            for y in range(Theme.HEIGHT):
                t = y / Theme.HEIGHT
                r = int(Theme.BG_TOP[0] * (1 - t) + Theme.BG_BOT[0] * t)
                g = int(Theme.BG_TOP[1] * (1 - t) + Theme.BG_BOT[1] * t)
                b = int(Theme.BG_TOP[2] * (1 - t) + Theme.BG_BOT[2] * t)
                pygame.draw.line(self._bg_cache, (r, g, b), (0, y), (Theme.WIDTH, y))
        self.screen.blit(self._bg_cache, (0, 0))

    def _draw_hud(self):
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 50)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)

        score_text = self.fonts["hud"].render(f"Score: {self.score}", True, Theme.GOLD)
        self.screen.blit(score_text, (20, 13))

        progress = self.fonts["hud"].render(
            f"Scenario {self.current_index + 1}/{len(self.scenarios)}", True, Theme.TEXT_PRIMARY
        )
        self.screen.blit(progress, progress.get_rect(center=(Theme.WIDTH // 2, 25)))

        if self.streak > 1:
            streak_text = self.fonts["hud"].render(f"🔥 {self.streak}", True, (255, 140, 50))
            self.screen.blit(streak_text, streak_text.get_rect(right=Theme.WIDTH - 20, centery=25))

    def _draw_story_box(self):
        """Draw the scenario text in a styled box."""
        if not self.current_scenario:
            return

        box_w = 800
        box_h = 180
        box_x = (Theme.WIDTH - box_w) // 2
        box_y = 80

        # Story box
        pygame.draw.rect(self.screen, Theme.STORY_BG, (box_x, box_y, box_w, box_h), border_radius=20)
        pygame.draw.rect(self.screen, Theme.CARD_BORDER, (box_x, box_y, box_w, box_h), 2, border_radius=20)

        # Label
        label = self.fonts["small"].render("What happened:", True, Theme.TEXT_MUTED)
        self.screen.blit(label, (box_x + 25, box_y + 15))

        # Story text — wrap if needed
        story = self.current_scenario["story"]
        words = story.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if self.fonts["story"].size(test_line)[0] < box_w - 60:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        for i, line in enumerate(lines):
            text_surf = self.fonts["story"].render(line, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, box_y + 70 + i * 36))
            self.screen.blit(text_surf, text_rect)

        # Question
        q = self.fonts["subtitle"].render("How would this make you feel?", True, Theme.TEXT_SECONDARY)
        q_rect = q.get_rect(center=(Theme.WIDTH // 2, box_y + box_h + 40))
        self.screen.blit(q, q_rect)

        # Character face (reacts to feedback)
        char_x = Theme.WIDTH // 2
        char_y = box_y + box_h + 120

        if self.state == self.STATE_FEEDBACK:
            if self.feedback_correct:
                self._draw_emotion_face(self.screen, char_x, char_y, 28, "Happy", Theme.SUCCESS)
                msg = self.fonts["body"].render("That's right! Great empathy!", True, Theme.SUCCESS)
            else:
                self._draw_emotion_face(self.screen, char_x, char_y, 28, "Worried", Theme.DANGER)
                correct_name = self.current_options[self.correct_option]
                msg = self.fonts["body"].render(f"The answer is: {correct_name}", True, Theme.DANGER)
            self.screen.blit(msg, msg.get_rect(center=(char_x, char_y + 50)))

            # Explanation
            explanation = self.current_scenario["explanation"]
            exp_surf = self.fonts["explain"].render(explanation, True, Theme.TEXT_SECONDARY)
            self.screen.blit(exp_surf, exp_surf.get_rect(center=(char_x, char_y + 85)))

    def _draw_options(self):
        """Draw emotion option cards."""
        for i, (option, rect) in enumerate(zip(self.current_options, self.option_rects)):
            emotion = EMOTIONS[option]
            is_hover = (i == self.hovered_option)
            is_selected = (i == self.selected_option)

            # Determine colors
            if self.state == self.STATE_FEEDBACK:
                if i == self.correct_option:
                    bg = Theme.SUCCESS
                    border = (150, 255, 190)
                elif is_selected and not self.feedback_correct:
                    bg = Theme.DANGER
                    border = (255, 150, 150)
                else:
                    bg = Theme.CARD_BG
                    border = Theme.CARD_BORDER
            elif is_hover:
                bg = Theme.CARD_HOVER
                border = emotion["color"]
            else:
                bg = Theme.CARD_BG
                border = Theme.CARD_BORDER

            # Grow on hover
            draw_rect = rect.copy()
            if is_hover and self.state == self.STATE_PLAYING:
                draw_rect.inflate_ip(6, 6)

            pygame.draw.rect(self.screen, bg, draw_rect, border_radius=Theme.CARD_RADIUS)
            pygame.draw.rect(self.screen, border, draw_rect, 3, border_radius=Theme.CARD_RADIUS)

            # Emotion face circle
            circle_y = draw_rect.centery - 20
            pygame.draw.circle(self.screen, emotion["color"], (draw_rect.centerx, circle_y), 35)
            pygame.draw.circle(self.screen, Theme.TEXT_PRIMARY, (draw_rect.centerx, circle_y), 35, 2)

            # Emotion face using drawn primitives
            self._draw_emotion_face(self.screen, draw_rect.centerx, circle_y, 30, option, emotion["color"])

            # Label
            label = self.fonts["button"].render(option, True, Theme.TEXT_PRIMARY)
            label_rect = label.get_rect(center=(draw_rect.centerx, draw_rect.bottom - 25))
            self.screen.blit(label, label_rect)

    def _draw_ready_screen(self):
        bounce = math.sin(time.time() * 2) * 8
        title = self.fonts["title"].render("Empathy Training", True, Theme.TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(Theme.WIDTH // 2, 250 + bounce)))

        desc = self.fonts["subtitle"].render("Read stories and identify how people feel!", True, Theme.TEXT_SECONDARY)
        self.screen.blit(desc, desc.get_rect(center=(Theme.WIDTH // 2, 330)))

        alpha = int(180 + 75 * math.sin(time.time() * 3))
        hint = self.fonts["body"].render("Click anywhere to start!", True, (alpha, alpha, min(255, alpha + 40)))
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 430)))

    def _draw_game_over(self):
        duration = time.time() - self.start_time if self.start_time else 0
        accuracy = (self.correct_count / max(1, self.total_answered)) * 100

        title = self.fonts["huge"].render("Well Done!", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(center=(Theme.WIDTH // 2, 150)))

        stars_count = 3 if accuracy >= 80 else 2 if accuracy >= 50 else 1
        stars = "* " * stars_count
        star_surf = self.fonts["huge"].render(stars.strip(), True, Theme.GOLD)
        self.screen.blit(star_surf, star_surf.get_rect(center=(Theme.WIDTH // 2, 240)))

        box_w, box_h = 400, 200
        box_x = (Theme.WIDTH - box_w) // 2
        box_y = 300
        pygame.draw.rect(self.screen, Theme.HUD_BG, (box_x, box_y, box_w, box_h), border_radius=16)
        pygame.draw.rect(self.screen, Theme.CARD_BORDER, (box_x, box_y, box_w, box_h), 2, border_radius=16)

        stats = [
            (f"Score: {self.score}", Theme.GOLD),
            (f"Correct: {self.correct_count}/{self.total_answered}", Theme.SUCCESS),
            (f"Accuracy: {accuracy:.0f}%", Theme.TEXT_SECONDARY),
            (f"Time: {int(duration)}s", Theme.TEXT_SECONDARY),
        ]
        for i, (text, color) in enumerate(stats):
            s = self.fonts["body"].render(text, True, color)
            self.screen.blit(s, s.get_rect(center=(Theme.WIDTH // 2, box_y + 35 + i * 42)))

        hint = self.fonts["body"].render("Click anywhere to finish", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 560)))

    def _process_cv_input(self, dt: float):
        """Process CV hand tracking input for answer selection."""
        if not self.cv_available or self.cv_detector is None:
            return

        self.cv_detector.update()

        # Update cooldown
        if self._cv_select_cooldown > 0:
            self._cv_select_cooldown -= dt

        if self.state == self.STATE_PLAYING and self._cv_select_cooldown <= 0:
            # Update hover based on hand cursor
            cursor = self.cv_detector.get_cursor()
            if cursor is not None:
                self.hovered_option = -1
                for i, rect in enumerate(self.option_rects):
                    if rect.collidepoint(cursor):
                        self.hovered_option = i
                        break

            # Check for pinch-based selection
            selected = self.cv_detector.check_selection(self.option_rects)
            if selected >= 0:
                # Simulate the click for this option
                rect = self.option_rects[selected]
                self._handle_click(rect.center)
                self._cv_select_cooldown = 1.5  # Prevent rapid re-selection

        elif self.state == self.STATE_READY:
            # Auto-start when pinch detected
            if self.cv_detector.is_selecting():
                self.state = self.STATE_PLAYING
                self.start_time = time.time()
                self._load_scenario()
                self._cv_select_cooldown = 1.0

    def run(self) -> dict:
        self._init_pygame()
        self.start_time = time.time()

        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            self.running = False
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self._handle_click(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        # Only update mouse hover if CV not active
                        if not self.cv_available:
                            self.hovered_option = -1
                            if self.state == self.STATE_PLAYING:
                                for i, rect in enumerate(self.option_rects):
                                    if rect.collidepoint(event.pos):
                                        self.hovered_option = i
                                        break

                # Process CV hand tracking input
                self._process_cv_input(dt)

                self._update(dt)
                self._draw_background()

                if self.state == self.STATE_READY:
                    self._draw_ready_screen()
                elif self.state == self.STATE_GAME_OVER:
                    self._draw_game_over()
                else:
                    self._draw_hud()
                    self._draw_story_box()
                    self._draw_options()

                # Draw CV cursor overlay
                if self.cv_available and self.cv_detector:
                    self.cv_detector.draw_cursor_on_surface(self.screen)
                    self.cv_detector.draw_no_hand_warning(self.screen)

                pygame.display.flip()
        finally:
            # Ensure camera is released
            self._stop_cv_detector()

        pygame.quit()

        duration = time.time() - self.start_time if self.start_time else 0
        return {
            "score": self.score,
            "scenarios_completed": self.total_answered,
            "correct": self.correct_count,
            "accuracy": round((self.correct_count / max(1, self.total_answered)) * 100, 1),
            "duration_seconds": round(duration, 1),
            "input_mode": "cv_hand_tracking" if self.cv_available else "mouse",
        }


def run(child_id: str = "") -> dict:
    game = EmpathyGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print(f"\nSession metrics: {metrics}")
