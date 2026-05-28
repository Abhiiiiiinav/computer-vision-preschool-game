"""
Teacher Admin Panel
=====================
Pygame-based GUI for teachers to manage game content.
Provides login, category browsing, and question CRUD operations.

Usage:
    python teacher_admin.py
"""

import os
import sys
import time
import math
import random
import pygame
from typing import Optional, Tuple, List, Dict

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from core.teacher_auth import TeacherAuth
from core.question_manager import QuestionManager, CATEGORY_INFO


# ═══════════════════════════════════════════════════════════════
# DESIGN TOKENS (matches main launcher)
# ═══════════════════════════════════════════════════════════════

class Theme:
    """Unified design tokens — dark, professional teacher theme."""

    WIDTH = 1280
    HEIGHT = 800
    FPS = 60
    TITLE = "[ADMIN] Teacher Admin Panel"

    # Colour palette
    BG_GRADIENT_TOP = (20, 22, 45)
    BG_GRADIENT_MID = (30, 35, 65)
    BG_GRADIENT_BOT = (40, 45, 80)

    # Accent colours
    PRIMARY = (100, 180, 255)
    SECONDARY = (255, 180, 100)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    PURPLE = (180, 130, 255)
    GOLD = (255, 215, 80)
    TEAL = (0, 210, 210)

    # Text
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 190, 220)
    TEXT_MUTED = (120, 130, 160)

    # Cards & Buttons
    CARD_BG = (50, 55, 90)
    CARD_HOVER = (65, 72, 115)
    CARD_BORDER = (80, 90, 140)
    CARD_RADIUS = 14

    # Input
    INPUT_BG = (40, 45, 80)
    INPUT_BORDER = (75, 85, 130)
    INPUT_ACTIVE = (100, 180, 255)
    INPUT_TEXT = (255, 255, 255)
    INPUT_PLACEHOLDER = (90, 100, 140)

    # Category colours
    CAT_COLOURS = {
        "colors":           (255, 120, 120),
        "animals":          (120, 200, 120),
        "fruits":           (255, 180, 80),
        "vegetables":       (100, 200, 200),
        "empathy_scenarios":(255, 210, 100),
        "reading_words":    (140, 180, 255),
        "memory_cards":     (200, 140, 255),
        "whos_that_riddles":(100, 220, 200),
    }

    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]
    PARTICLE_COUNT = 20


# ═══════════════════════════════════════════════════════════════
# HELPER UTILITIES
# ═══════════════════════════════════════════════════════════════

def lerp_color(c1: Tuple, c2: Tuple, t: float) -> Tuple[int, ...]:
    t = max(0.0, min(1.0, t))
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def draw_rounded_rect(surface, rect, color, radius, border=0, border_color=None):
    x, y, w, h = rect
    radius = min(radius, w // 2, h // 2)
    if border > 0 and border_color:
        border_rect = (x - border, y - border, w + 2 * border, h + 2 * border)
        _fill_rounded_rect(surface, border_rect, border_color, radius + border)
    _fill_rounded_rect(surface, rect, color, radius)


def _fill_rounded_rect(surface, rect, color, radius):
    x, y, w, h = rect
    radius = min(radius, w // 2, h // 2)
    pygame.draw.rect(surface, color, (x + radius, y, w - 2 * radius, h))
    pygame.draw.rect(surface, color, (x, y + radius, w, h - 2 * radius))
    pygame.draw.circle(surface, color, (x + radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + radius, y + h - radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + h - radius), radius)


def draw_gradient_bg(surface, top, bot, mid=None):
    h = surface.get_height()
    w = surface.get_width()
    for y in range(h):
        t = y / h
        if mid and t < 0.5:
            color = lerp_color(top, mid, t * 2)
        elif mid:
            color = lerp_color(mid, bot, (t - 0.5) * 2)
        else:
            color = lerp_color(top, bot, t)
        pygame.draw.line(surface, color, (0, y), (w, y))


class Particle:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.uniform(0, Theme.WIDTH)
        self.y = random.uniform(0, Theme.HEIGHT)
        self.size = random.uniform(2, 5)
        self.speed = random.uniform(0.15, 0.5)
        self.alpha = random.randint(20, 60)
        self.wobble = random.uniform(0, math.pi * 2)
        self.wobble_speed = random.uniform(0.4, 1.2)

    def update(self, dt):
        self.y -= self.speed * dt * 30
        self.x += math.sin(time.time() * self.wobble_speed + self.wobble) * 0.2
        if self.y < -10:
            self.y = Theme.HEIGHT + 10
            self.x = random.uniform(0, Theme.WIDTH)

    def draw(self, surface):
        alpha = int(self.alpha * (0.5 + 0.5 * math.sin(time.time() * 1.5 + self.wobble)))
        s = pygame.Surface((int(self.size * 4), int(self.size * 4)), pygame.SRCALPHA)
        pygame.draw.circle(s, (*Theme.TEAL[:3], alpha),
                           (int(self.size * 2), int(self.size * 2)), int(self.size))
        surface.blit(s, (int(self.x - self.size * 2), int(self.y - self.size * 2)))


# ═══════════════════════════════════════════════════════════════
# TEACHER ADMIN APPLICATION
# ═══════════════════════════════════════════════════════════════

class TeacherAdmin:
    """Pygame-based Teacher Admin Panel."""

    # States
    STATE_LOGIN = "login"
    STATE_CATEGORIES = "categories"
    STATE_QUESTION_LIST = "question_list"
    STATE_ADD_QUESTION = "add_question"
    STATE_EDIT_QUESTION = "edit_question"
    STATE_DELETE_CONFIRM = "delete_confirm"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption(Theme.TITLE)
        self.clock = pygame.time.Clock()

        # Init fonts
        self.font_family = None
        for f in Theme.FONT_FAMILIES:
            try:
                test = pygame.font.SysFont(f, 20)
                if test:
                    self.font_family = f
                    break
            except Exception:
                continue

        self.fonts = {
            "title":    pygame.font.SysFont(self.font_family, 48, bold=True),
            "subtitle": pygame.font.SysFont(self.font_family, 28),
            "body":     pygame.font.SysFont(self.font_family, 22),
            "small":    pygame.font.SysFont(self.font_family, 18),
            "button":   pygame.font.SysFont(self.font_family, 24, bold=True),
            "icon":     pygame.font.SysFont(self.font_family, 48),
            "huge":     pygame.font.SysFont(self.font_family, 64, bold=True),
            "header":   pygame.font.SysFont(self.font_family, 36, bold=True),
            "pin":      pygame.font.SysFont(self.font_family, 40, bold=True),
        }

        # Core systems
        self.auth = TeacherAuth()
        self.qm = QuestionManager()

        # State
        self.state = self.STATE_LOGIN
        self.running = True
        self.logged_in_teacher = ""
        self.hover_index = -1
        self.particles = [Particle() for _ in range(Theme.PARTICLE_COUNT)]
        self.status_msg = ""
        self.status_color = Theme.SUCCESS
        self.status_timer = 0.0

        # Login state
        self.login_pin = ""
        self.login_error = ""

        # Category browser
        self.selected_category = ""

        # Question list state
        self.questions = []
        self.scroll_offset = 0
        self.max_visible = 8

        # Add/Edit form state
        self.form_fields = {}  # {field_name: value}
        self.form_field_names = []
        self.form_active_field = ""
        self.editing_question_id = ""

        # Delete confirmation
        self.delete_question_id = ""
        self.delete_question_text = ""

    # ─── MAIN LOOP ────────────────────────────────────────────

    def run(self):
        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self._handle_event(event)

            # Update
            for p in self.particles:
                p.update(dt)
            if self.status_timer > 0:
                self.status_timer -= dt

            # Draw
            draw_gradient_bg(self.screen, Theme.BG_GRADIENT_TOP,
                             Theme.BG_GRADIENT_BOT, Theme.BG_GRADIENT_MID)
            for p in self.particles:
                p.draw(self.screen)

            self._draw()

            # Status message overlay
            if self.status_timer > 0 and self.status_msg:
                self._draw_status_message()

            pygame.display.flip()

        pygame.quit()

    def _show_status(self, msg: str, color=None, duration=2.0):
        self.status_msg = msg
        self.status_color = color or Theme.SUCCESS
        self.status_timer = duration

    def _draw_status_message(self):
        alpha = min(255, int(self.status_timer * 255))
        msg_surf = self.fonts["body"].render(self.status_msg, True, self.status_color)
        bg_w = msg_surf.get_width() + 40
        bg_h = 50
        bg_x = (Theme.WIDTH - bg_w) // 2
        bg_y = Theme.HEIGHT - 80

        bg_surf = pygame.Surface((bg_w, bg_h), pygame.SRCALPHA)
        draw_rounded_rect(bg_surf, (0, 0, bg_w, bg_h), (*Theme.CARD_BG[:3], min(220, alpha)), 12)
        self.screen.blit(bg_surf, (bg_x, bg_y))
        self.screen.blit(msg_surf, msg_surf.get_rect(center=(Theme.WIDTH // 2, bg_y + bg_h // 2)))

    def _handle_event(self, event):
        if self.state == self.STATE_LOGIN:
            self._handle_login_event(event)
        elif self.state == self.STATE_CATEGORIES:
            self._handle_categories_event(event)
        elif self.state == self.STATE_QUESTION_LIST:
            self._handle_question_list_event(event)
        elif self.state == self.STATE_ADD_QUESTION:
            self._handle_form_event(event)
        elif self.state == self.STATE_EDIT_QUESTION:
            self._handle_form_event(event)
        elif self.state == self.STATE_DELETE_CONFIRM:
            self._handle_delete_event(event)

    def _draw(self):
        if self.state == self.STATE_LOGIN:
            self._draw_login()
        elif self.state == self.STATE_CATEGORIES:
            self._draw_categories()
        elif self.state == self.STATE_QUESTION_LIST:
            self._draw_question_list()
        elif self.state in (self.STATE_ADD_QUESTION, self.STATE_EDIT_QUESTION):
            self._draw_form()
        elif self.state == self.STATE_DELETE_CONFIRM:
            self._draw_question_list()
            self._draw_delete_confirm()

    # ═══════════════════════════════════════════════════════════
    # LOGIN SCREEN
    # ═══════════════════════════════════════════════════════════

    def _handle_login_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_RETURN:
                self._submit_login()
            elif event.key == pygame.K_BACKSPACE:
                self.login_pin = self.login_pin[:-1]
                self.login_error = ""
            elif event.unicode and event.unicode.isdigit() and len(self.login_pin) < 6:
                self.login_pin += event.unicode
                self.login_error = ""

    def _submit_login(self):
        teachers = self.auth.get_all_teachers()
        if not teachers:
            self.login_error = "No teachers registered!"
            return

        # Try PIN against all teachers
        for name in teachers:
            if self.auth.verify_pin(name, self.login_pin):
                self.logged_in_teacher = name
                self.state = self.STATE_CATEGORIES
                self.hover_index = -1
                self.login_pin = ""
                self.login_error = ""
                return

        self.login_error = "Incorrect PIN. Try again!"
        self.login_pin = ""

    def _draw_login(self):
        cx = Theme.WIDTH // 2

        # Title
        title = self.fonts["title"].render("Teacher Admin", True, Theme.TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(centerx=cx, y=80))

        subtitle = self.fonts["subtitle"].render("Enter your PIN to continue", True, Theme.TEXT_SECONDARY)
        self.screen.blit(subtitle, subtitle.get_rect(centerx=cx, y=150))

        # Decorative line
        pygame.draw.line(self.screen, Theme.TEAL,
                         (cx - 150, 200), (cx + 150, 200), 2)

        # Lock icon
        lock_icon = self.fonts["huge"].render("[LOCK]", True, Theme.TEAL)
        self.screen.blit(lock_icon, lock_icon.get_rect(centerx=cx, y=240))

        # PIN display (masked)
        pin_card = (cx - 200, 340, 400, 80)
        draw_rounded_rect(self.screen, pin_card, Theme.INPUT_BG, 12, 2, Theme.INPUT_ACTIVE)

        if self.login_pin:
            dots = "● " * len(self.login_pin)
            pin_surf = self.fonts["pin"].render(dots.strip(), True, Theme.TEXT_PRIMARY)
        else:
            pin_surf = self.fonts["subtitle"].render("Enter PIN...", True, Theme.INPUT_PLACEHOLDER)
        self.screen.blit(pin_surf, pin_surf.get_rect(center=(cx, 380)))

        # Blinking cursor
        if int(time.time() * 2) % 2 == 0:
            cursor_x = cx + (self.fonts["pin"].size("● " * len(self.login_pin))[0] // 2 if self.login_pin else 0)
            if not self.login_pin:
                cursor_x = cx + 60
            pygame.draw.line(self.screen, Theme.INPUT_ACTIVE,
                             (cursor_x, 360), (cursor_x, 400), 2)

        # Error message
        if self.login_error:
            err = self.fonts["body"].render(self.login_error, True, Theme.DANGER)
            self.screen.blit(err, err.get_rect(centerx=cx, y=440))

        # Hint
        hint = self.fonts["small"].render("Default PIN: 1234  •  Press ESC to exit", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(centerx=cx, y=500))

        # Footer
        footer = self.fonts["small"].render("Smart Learning System — Teacher Panel", True, Theme.TEXT_MUTED)
        self.screen.blit(footer, footer.get_rect(centerx=cx, y=Theme.HEIGHT - 40))

    # ═══════════════════════════════════════════════════════════
    # CATEGORY BROWSER
    # ═══════════════════════════════════════════════════════════

    def _handle_categories_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = self.STATE_LOGIN
                self.logged_in_teacher = ""
                self.hover_index = -1

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            categories = self.qm.get_categories()

            for i, cat in enumerate(categories):
                rect = self._get_category_card_rect(i, len(categories))
                if rect.collidepoint(mx, my):
                    self.selected_category = cat["name"]
                    self.questions = self.qm.get_questions(cat["name"])
                    self.scroll_offset = 0
                    self.state = self.STATE_QUESTION_LIST
                    self.hover_index = -1
                    return

            # Logout button
            logout_rect = pygame.Rect(Theme.WIDTH - 160, 30, 130, 40)
            if logout_rect.collidepoint(mx, my):
                self.state = self.STATE_LOGIN
                self.logged_in_teacher = ""
                self.hover_index = -1

        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            categories = self.qm.get_categories()
            self.hover_index = -1
            for i in range(len(categories)):
                rect = self._get_category_card_rect(i, len(categories))
                if rect.collidepoint(mx, my):
                    self.hover_index = i
                    break

    def _get_category_card_rect(self, index, total):
        card_w = 240
        card_h = 200
        gap = 24
        cols = min(total, 4)
        total_w = cols * card_w + (cols - 1) * gap
        start_x = (Theme.WIDTH - total_w) // 2
        row = index // 4
        col = index % 4
        x = start_x + col * (card_w + gap)
        y = 220 + row * (card_h + gap)
        return pygame.Rect(x, y, card_w, card_h)

    def _draw_categories(self):
        cx = Theme.WIDTH // 2

        # Header
        greeting = self.fonts["title"].render(f"Welcome, {self.logged_in_teacher}!", True, Theme.TEXT_PRIMARY)
        self.screen.blit(greeting, greeting.get_rect(centerx=cx, y=50))

        subtitle = self.fonts["body"].render("Select a category to manage content", True, Theme.TEXT_SECONDARY)
        self.screen.blit(subtitle, subtitle.get_rect(centerx=cx, y=110))

        pygame.draw.line(self.screen, Theme.TEAL, (cx - 200, 150), (cx + 200, 150), 2)

        # Logout button
        logout_rect = pygame.Rect(Theme.WIDTH - 160, 30, 130, 40)
        draw_rounded_rect(self.screen, logout_rect, Theme.DANGER, 10)
        logout_text = self.fonts["small"].render("[EXIT] Logout", True, Theme.TEXT_PRIMARY)
        self.screen.blit(logout_text, logout_text.get_rect(center=logout_rect.center))

        # Category cards
        categories = self.qm.get_categories()
        for i, cat in enumerate(categories):
            self._draw_category_card(i, cat, len(categories))

        # Footer
        total_q = sum(c["count"] for c in categories)
        footer = self.fonts["small"].render(
            f"Total Items: {total_q}  •  Categories: {len(categories)}  •  Press ESC to logout",
            True, Theme.TEXT_MUTED
        )
        self.screen.blit(footer, footer.get_rect(centerx=cx, y=Theme.HEIGHT - 40))

    def _draw_category_card(self, index, cat, total):
        rect = self._get_category_card_rect(index, total)
        is_hover = self.hover_index == index
        cat_color = Theme.CAT_COLOURS.get(cat["name"], Theme.PRIMARY)

        grow = 4 if is_hover else 0
        card_rect = (rect.x - grow, rect.y - grow, rect.w + grow * 2, rect.h + grow * 2)

        bg_color = lerp_color(Theme.CARD_BG, cat_color, 0.2 if is_hover else 0.08)
        border_color = cat_color if is_hover else lerp_color(Theme.CARD_BORDER, cat_color, 0.3)
        draw_rounded_rect(self.screen, card_rect, bg_color, Theme.CARD_RADIUS, 2, border_color)

        ccx = rect.centerx

        # Icon
        icon = self.fonts["icon"].render(cat["icon"], True, cat_color)
        self.screen.blit(icon, icon.get_rect(centerx=ccx, y=rect.y + 25))

        # Label
        label = self.fonts["button"].render(cat["label"], True, Theme.TEXT_PRIMARY)
        self.screen.blit(label, label.get_rect(centerx=ccx, y=rect.y + 95))

        # Count badge
        count_text = f"{cat['count']} items"
        count = self.fonts["small"].render(count_text, True, Theme.TEXT_SECONDARY)
        self.screen.blit(count, count.get_rect(centerx=ccx, y=rect.y + 120))

        # Group label
        group_text = self.fonts["small"].render(cat.get("group", ""), True, Theme.TEXT_MUTED)
        self.screen.blit(group_text, group_text.get_rect(centerx=ccx, y=rect.y + 148))

        # Accent line
        pygame.draw.line(self.screen, cat_color,
                         (rect.x + 20, rect.y + rect.h - 5),
                         (rect.x + rect.w - 20, rect.y + rect.h - 5), 3)

    # ═══════════════════════════════════════════════════════════
    # QUESTION LIST
    # ═══════════════════════════════════════════════════════════

    def _handle_question_list_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = self.STATE_CATEGORIES
                self.hover_index = -1
            elif event.key == pygame.K_UP:
                self.scroll_offset = max(0, self.scroll_offset - 1)
            elif event.key == pygame.K_DOWN:
                max_scroll = max(0, len(self.questions) - self.max_visible)
                self.scroll_offset = min(max_scroll, self.scroll_offset + 1)

        elif event.type == pygame.MOUSEWHEEL:
            max_scroll = max(0, len(self.questions) - self.max_visible)
            self.scroll_offset = max(0, min(max_scroll, self.scroll_offset - event.y))

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # Back button
            back_rect = pygame.Rect(30, 30, 120, 40)
            if back_rect.collidepoint(mx, my):
                self.state = self.STATE_CATEGORIES
                self.hover_index = -1
                return

            # Add New button
            add_rect = pygame.Rect(Theme.WIDTH - 200, 30, 170, 40)
            if add_rect.collidepoint(mx, my):
                self._init_add_form()
                return

            # Per-row Edit/Delete buttons
            visible = self.questions[self.scroll_offset:self.scroll_offset + self.max_visible]
            for i, q in enumerate(visible):
                row_y = 185 + i * 68
                edit_rect = pygame.Rect(Theme.WIDTH - 230, row_y + 12, 80, 36)
                delete_rect = pygame.Rect(Theme.WIDTH - 140, row_y + 12, 80, 36)

                if edit_rect.collidepoint(mx, my):
                    self._init_edit_form(q)
                    return
                if delete_rect.collidepoint(mx, my):
                    self.delete_question_id = q.get("id", "")
                    # Use first text field as preview
                    cat_fields = CATEGORY_INFO.get(self.selected_category, {}).get("fields", [])
                    preview_key = cat_fields[0] if cat_fields else "question_text"
                    self.delete_question_text = str(q.get(preview_key, q.get("question_text", "")))
                    self.state = self.STATE_DELETE_CONFIRM
                    return

    def _draw_question_list(self):
        cx = Theme.WIDTH // 2
        cat_info = CATEGORY_INFO.get(self.selected_category, {})
        cat_label = cat_info.get("label", self.selected_category)
        cat_color = Theme.CAT_COLOURS.get(self.selected_category, Theme.PRIMARY)
        cat_fields = cat_info.get("fields", ["question_text"])

        # Header
        header = self.fonts["header"].render(f"{cat_info.get('icon', '[*]')} {cat_label}", True, Theme.TEXT_PRIMARY)
        self.screen.blit(header, header.get_rect(centerx=cx, y=30))

        count_text = self.fonts["body"].render(f"{len(self.questions)} items", True, Theme.TEXT_SECONDARY)
        self.screen.blit(count_text, count_text.get_rect(centerx=cx, y=80))

        # Back button
        back_rect = pygame.Rect(30, 30, 120, 40)
        draw_rounded_rect(self.screen, back_rect, Theme.CARD_BG, 10, 1, Theme.CARD_BORDER)
        back_text = self.fonts["small"].render("← Back", True, Theme.TEXT_SECONDARY)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))

        # Add New button
        add_rect = pygame.Rect(Theme.WIDTH - 200, 30, 170, 40)
        draw_rounded_rect(self.screen, add_rect, Theme.SUCCESS, 10)
        add_text = self.fonts["small"].render("+ Add New", True, Theme.TEXT_PRIMARY)
        self.screen.blit(add_text, add_text.get_rect(center=add_rect.center))

        # Column headers — dynamic based on category fields
        hdr_y = 130
        draw_rounded_rect(self.screen, (40, hdr_y, Theme.WIDTH - 80, 40),
                          lerp_color(Theme.CARD_BG, cat_color, 0.15), 8)

        # Build dynamic column layout: ID + up to 3 data fields + Actions
        display_fields = cat_fields[:3]  # show at most 3 data columns
        col_positions = [70]  # ID column
        field_width = max(120, (Theme.WIDTH - 400) // max(len(display_fields), 1))
        for fi in range(len(display_fields)):
            col_positions.append(180 + fi * field_width)
        actions_x = Theme.WIDTH - 180

        # Draw headers
        hdr_surf = self.fonts["small"].render("ID", True, Theme.TEXT_SECONDARY)
        self.screen.blit(hdr_surf, (col_positions[0], hdr_y + 10))
        for fi, fname in enumerate(display_fields):
            hdr_surf = self.fonts["small"].render(fname.replace("_", " ").title(), True, Theme.TEXT_SECONDARY)
            self.screen.blit(hdr_surf, (col_positions[fi + 1], hdr_y + 10))
        hdr_surf = self.fonts["small"].render("Actions", True, Theme.TEXT_SECONDARY)
        self.screen.blit(hdr_surf, (actions_x, hdr_y + 10))

        # Scrollable item rows
        visible = self.questions[self.scroll_offset:self.scroll_offset + self.max_visible]
        for i, q in enumerate(visible):
            row_y = 185 + i * 68
            is_even = i % 2 == 0
            row_bg = Theme.CARD_BG if is_even else lerp_color(Theme.CARD_BG, Theme.BG_GRADIENT_MID, 0.5)
            draw_rounded_rect(self.screen, (40, row_y, Theme.WIDTH - 80, 60), row_bg, 8)

            # ID
            id_text = self.fonts["small"].render(q.get("id", "—"), True, Theme.TEXT_MUTED)
            self.screen.blit(id_text, (col_positions[0], row_y + 20))

            # Data fields
            for fi, fname in enumerate(display_fields):
                val = q.get(fname, "—")
                if isinstance(val, (list, dict)):
                    val = str(val)[:30]
                else:
                    val = str(val)
                if len(val) > 35:
                    val = val[:32] + "..."
                clip_rect = pygame.Rect(col_positions[fi + 1], row_y, field_width - 10, 60)
                self.screen.set_clip(clip_rect)
                val_surf = self.fonts["small"].render(val, True, Theme.TEXT_PRIMARY)
                self.screen.blit(val_surf, (col_positions[fi + 1], row_y + 20))
                self.screen.set_clip(None)

            # Edit button
            edit_rect = pygame.Rect(Theme.WIDTH - 230, row_y + 12, 80, 36)
            draw_rounded_rect(self.screen, edit_rect, Theme.PRIMARY, 8)
            edit_text = self.fonts["small"].render("Edit", True, Theme.TEXT_PRIMARY)
            self.screen.blit(edit_text, edit_text.get_rect(center=edit_rect.center))

            # Delete button
            delete_rect = pygame.Rect(Theme.WIDTH - 140, row_y + 12, 80, 36)
            draw_rounded_rect(self.screen, delete_rect, Theme.DANGER, 8)
            del_text = self.fonts["small"].render("Delete", True, Theme.TEXT_PRIMARY)
            self.screen.blit(del_text, del_text.get_rect(center=delete_rect.center))

        # Scroll indicator
        if len(self.questions) > self.max_visible:
            total = len(self.questions)
            scroll_info = self.fonts["small"].render(
                f"Showing {self.scroll_offset + 1}-{min(self.scroll_offset + self.max_visible, total)} of {total}  •  Scroll ↑↓",
                True, Theme.TEXT_MUTED
            )
            self.screen.blit(scroll_info, scroll_info.get_rect(centerx=cx, y=Theme.HEIGHT - 45))

        # Empty state
        if not self.questions:
            empty = self.fonts["subtitle"].render("No questions yet! Click '+ Add New' to create one.", True, Theme.TEXT_MUTED)
            self.screen.blit(empty, empty.get_rect(centerx=cx, y=400))

    # ═══════════════════════════════════════════════════════════
    # ADD / EDIT FORM
    # ═══════════════════════════════════════════════════════════

    def _init_add_form(self):
        cat_info = CATEGORY_INFO.get(self.selected_category, {})
        self.form_field_names = list(cat_info.get("fields", []))
        self.form_fields = {f: "" for f in self.form_field_names}
        self.form_active_field = self.form_field_names[0] if self.form_field_names else ""
        self.editing_question_id = ""
        self.state = self.STATE_ADD_QUESTION

    def _init_edit_form(self, question: Dict):
        cat_info = CATEGORY_INFO.get(self.selected_category, {})
        self.form_field_names = list(cat_info.get("fields", []))
        self.form_fields = {}
        for f in self.form_field_names:
            val = question.get(f, "")
            if isinstance(val, (list, dict)):
                import json as _json
                self.form_fields[f] = _json.dumps(val, ensure_ascii=False)
            else:
                self.form_fields[f] = str(val) if val else ""
        self.form_active_field = self.form_field_names[0] if self.form_field_names else ""
        self.editing_question_id = question.get("id", "")
        self.state = self.STATE_EDIT_QUESTION

    def _handle_form_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = self.STATE_QUESTION_LIST
                return

            if event.key == pygame.K_TAB:
                if self.form_field_names:
                    idx = self.form_field_names.index(self.form_active_field) if self.form_active_field in self.form_field_names else 0
                    self.form_active_field = self.form_field_names[(idx + 1) % len(self.form_field_names)]
                return

            if event.key == pygame.K_RETURN:
                self._submit_form()
                return

            if event.key == pygame.K_BACKSPACE:
                if self.form_active_field in self.form_fields:
                    self.form_fields[self.form_active_field] = self.form_fields[self.form_active_field][:-1]
                return

            # Text input
            if event.unicode and event.unicode.isprintable():
                if self.form_active_field in self.form_fields:
                    if len(self.form_fields[self.form_active_field]) < 200:
                        self.form_fields[self.form_active_field] += event.unicode

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            cx = Theme.WIDTH // 2

            # Field clicks
            for fi, fname in enumerate(self.form_field_names):
                fy = 200 + fi * 80
                field_rect = pygame.Rect(cx - 280, fy + 30, 560, 45)
                if field_rect.collidepoint(mx, my):
                    self.form_active_field = fname

            # Save button
            btn_y = 200 + len(self.form_field_names) * 80 + 30
            save_rect = pygame.Rect(cx - 130, btn_y, 120, 50)
            if save_rect.collidepoint(mx, my):
                self._submit_form()

            # Cancel button
            cancel_rect = pygame.Rect(cx + 10, btn_y, 120, 50)
            if cancel_rect.collidepoint(mx, my):
                self.state = self.STATE_QUESTION_LIST

    def _submit_form(self):
        import json as _json
        # Validate: at least first field must be non-empty
        if self.form_field_names:
            first_val = self.form_fields.get(self.form_field_names[0], "").strip()
            if not first_val:
                self._show_status(f"{self.form_field_names[0].replace('_', ' ').title()} is required!", Theme.DANGER)
                return

        # Build data dict, attempt to parse JSON for list/dict fields
        data = {}
        for fname in self.form_field_names:
            raw = self.form_fields.get(fname, "").strip()
            if raw.startswith("[") or raw.startswith("{"):
                try:
                    data[fname] = _json.loads(raw)
                except _json.JSONDecodeError:
                    data[fname] = raw
            else:
                data[fname] = raw

        if self.state == self.STATE_ADD_QUESTION:
            new_id = self.qm.add_item(self.selected_category, data)
            if new_id:
                self._show_status(f"[OK] Item {new_id} added!", Theme.SUCCESS)
            else:
                self._show_status("Failed to add item!", Theme.DANGER)
                return

        elif self.state == self.STATE_EDIT_QUESTION:
            success = self.qm.update_item(
                category=self.selected_category,
                question_id=self.editing_question_id,
                updates=data,
            )
            if success:
                self._show_status(f"[OK] Item {self.editing_question_id} updated!", Theme.SUCCESS)
            else:
                self._show_status("Failed to update item!", Theme.DANGER)
                return

        # Refresh and go back
        self.questions = self.qm.get_questions(self.selected_category)
        self.state = self.STATE_QUESTION_LIST

    def _draw_form(self):
        cx = Theme.WIDTH // 2
        is_edit = self.state == self.STATE_EDIT_QUESTION
        cat_color = Theme.CAT_COLOURS.get(self.selected_category, Theme.PRIMARY)

        # Title
        title_text = f"Edit Item — {self.editing_question_id}" if is_edit else "Add New Item"
        title = self.fonts["header"].render(title_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(centerx=cx, y=40))

        cat_label = CATEGORY_INFO.get(self.selected_category, {}).get("label", "")
        sub = self.fonts["body"].render(f"Category: {cat_label}", True, cat_color)
        self.screen.blit(sub, sub.get_rect(centerx=cx, y=90))

        pygame.draw.line(self.screen, cat_color, (cx - 150, 125), (cx + 150, 125), 2)

        # Form card background
        form_h = max(400, len(self.form_field_names) * 80 + 180)
        form_bg = (cx - 320, 145, 640, form_h)
        draw_rounded_rect(self.screen, form_bg, Theme.CARD_BG, 16, 1, Theme.CARD_BORDER)

        # ── Dynamic fields ──
        for fi, fname in enumerate(self.form_field_names):
            fy = 200 + fi * 80
            is_active = self.form_active_field == fname

            # Label
            label_text = fname.replace("_", " ").title() + ":"
            f_label = self.fonts["body"].render(label_text, True, Theme.TEXT_SECONDARY)
            self.screen.blit(f_label, (cx - 280, fy - 5))

            # Input field
            f_rect = (cx - 280, fy + 30, 560, 45)
            f_border = Theme.INPUT_ACTIVE if is_active else Theme.INPUT_BORDER
            draw_rounded_rect(self.screen, f_rect, Theme.INPUT_BG, 8, 2, f_border)

            val = self.form_fields.get(fname, "")
            if val:
                f_surf = self.fonts["body"].render(val, True, Theme.INPUT_TEXT)
            else:
                f_surf = self.fonts["body"].render(f"Enter {fname.replace('_', ' ')}...", True, Theme.INPUT_PLACEHOLDER)

            clip = pygame.Rect(cx - 270, fy + 30, 540, 45)
            self.screen.set_clip(clip)
            self.screen.blit(f_surf, (cx - 268, fy + 42))
            self.screen.set_clip(None)

            # Cursor
            if is_active and int(time.time() * 2) % 2 == 0:
                cw = self.fonts["body"].size(val)[0]
                cx_pos = cx - 268 + cw
                pygame.draw.line(self.screen, Theme.INPUT_ACTIVE, (cx_pos, fy + 36), (cx_pos, fy + 68), 2)

        # ── Submit / Cancel buttons ──
        btn_y = 200 + len(self.form_field_names) * 80 + 30
        save_rect = (cx - 130, btn_y, 120, 50)
        draw_rounded_rect(self.screen, save_rect, Theme.SUCCESS, 12)
        save_text = self.fonts["button"].render("Save", True, Theme.TEXT_PRIMARY)
        self.screen.blit(save_text, save_text.get_rect(center=(cx - 70, btn_y + 25)))

        cancel_rect = (cx + 10, btn_y, 120, 50)
        draw_rounded_rect(self.screen, cancel_rect, Theme.CARD_BG, 12, 1, Theme.CARD_BORDER)
        cancel_text = self.fonts["button"].render("Cancel", True, Theme.TEXT_SECONDARY)
        self.screen.blit(cancel_text, cancel_text.get_rect(center=(cx + 70, btn_y + 25)))

        # Hint
        hint = self.fonts["small"].render("TAB to switch fields  •  ENTER to save  •  ESC to cancel", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(centerx=cx, y=Theme.HEIGHT - 30))

    # ═══════════════════════════════════════════════════════════
    # DELETE CONFIRMATION
    # ═══════════════════════════════════════════════════════════

    def _handle_delete_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_n:
                self.state = self.STATE_QUESTION_LIST
            elif event.key == pygame.K_y or event.key == pygame.K_RETURN:
                self._confirm_delete()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            cx = Theme.WIDTH // 2

            yes_rect = pygame.Rect(cx - 140, 440, 120, 48)
            no_rect = pygame.Rect(cx + 20, 440, 120, 48)

            if yes_rect.collidepoint(mx, my):
                self._confirm_delete()
            elif no_rect.collidepoint(mx, my):
                self.state = self.STATE_QUESTION_LIST

    def _confirm_delete(self):
        success = self.qm.delete_question(self.selected_category, self.delete_question_id)
        if success:
            self._show_status(f"[OK] Question {self.delete_question_id} deleted!", Theme.DANGER)
        else:
            self._show_status("Failed to delete question!", Theme.DANGER)

        self.questions = self.qm.get_questions(self.selected_category)
        self.state = self.STATE_QUESTION_LIST

    def _draw_delete_confirm(self):
        # Dimmed overlay
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        cx = Theme.WIDTH // 2
        # Modal card
        card_w, card_h = 500, 250
        card_x = cx - card_w // 2
        card_y = (Theme.HEIGHT - card_h) // 2
        draw_rounded_rect(self.screen, (card_x, card_y, card_w, card_h),
                          Theme.CARD_BG, 20, 2, Theme.DANGER)

        # Warning icon
        warn = self.fonts["icon"].render("[!]", True, Theme.DANGER)
        self.screen.blit(warn, warn.get_rect(centerx=cx, y=card_y + 20))

        # Message
        msg1 = self.fonts["button"].render("Delete this question?", True, Theme.TEXT_PRIMARY)
        self.screen.blit(msg1, msg1.get_rect(centerx=cx, y=card_y + 85))

        qt = self.delete_question_text
        if len(qt) > 40:
            qt = qt[:37] + "..."
        msg2 = self.fonts["body"].render(f'"{qt}"', True, Theme.TEXT_SECONDARY)
        self.screen.blit(msg2, msg2.get_rect(centerx=cx, y=card_y + 125))

        msg3 = self.fonts["small"].render(f"ID: {self.delete_question_id}", True, Theme.TEXT_MUTED)
        self.screen.blit(msg3, msg3.get_rect(centerx=cx, y=card_y + 160))

        # Buttons
        yes_rect = (cx - 140, card_y + 195, 120, 48)
        draw_rounded_rect(self.screen, yes_rect, Theme.DANGER, 10)
        yes_text = self.fonts["button"].render("Yes", True, Theme.TEXT_PRIMARY)
        self.screen.blit(yes_text, yes_text.get_rect(center=(cx - 80, card_y + 219)))

        no_rect = (cx + 20, card_y + 195, 120, 48)
        draw_rounded_rect(self.screen, no_rect, Theme.CARD_BG, 10, 1, Theme.CARD_BORDER)
        no_text = self.fonts["button"].render("Cancel", True, Theme.TEXT_SECONDARY)
        self.screen.blit(no_text, no_text.get_rect(center=(cx + 80, card_y + 219)))


# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def run_admin():
    """Launch the Teacher Admin Panel."""
    admin = TeacherAdmin()
    admin.run()


if __name__ == "__main__":
    run_admin()
