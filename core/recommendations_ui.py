"""
Recommendations UI Component
=============================
Pygame UI component for displaying AI recommendations and statistics.
"""

from typing import Dict, Tuple
import pygame


class RecommendationsUI:
    """Pygame UI component for displaying recommendations and statistics."""
    
    # Color constants
    COLOR_BACKGROUND = (240, 240, 245)
    COLOR_PANEL = (255, 255, 255)
    COLOR_TEXT = (50, 50, 50)
    COLOR_HEADER = (70, 130, 180)
    COLOR_EASY = (76, 175, 80)
    COLOR_MEDIUM = (255, 193, 7)
    COLOR_HARD = (244, 67, 54)
    COLOR_PROGRESS_BG = (220, 220, 220)
    COLOR_PROGRESS_FILL = (76, 175, 80)
    COLOR_CLOUD = (100, 149, 237)
    COLOR_OFFLINE = (158, 158, 158)
    
    def __init__(self, screen: pygame.Surface, fonts: Dict):
        """Initialize recommendations UI.
        
        Args:
            screen: Pygame display surface
            fonts: Dictionary of loaded fonts (e.g., {'title': font_obj, 'body': font_obj})
        """
        self.screen = screen
        self.fonts = fonts
        
        # Default fonts if not provided
        if not fonts:
            self.fonts = {
                'title': pygame.font.Font(None, 48),
                'header': pygame.font.Font(None, 36),
                'body': pygame.font.Font(None, 28),
                'small': pygame.font.Font(None, 24)
            }
    
    def render(self, recommendations: Dict, position: Tuple[int, int]) -> None:
        """Render recommendations panel on screen.
        
        Args:
            recommendations: Dict with recommended_difficulty, message, focus_message, etc.
            position: (x, y) position for panel top-left corner
        """
        x, y = position
        panel_width = 600
        panel_height = 300
        padding = 20
        
        # Draw panel background
        panel_rect = pygame.Rect(x, y, panel_width, panel_height)
        pygame.draw.rect(self.screen, self.COLOR_PANEL, panel_rect)
        pygame.draw.rect(self.screen, self.COLOR_HEADER, panel_rect, 3)
        
        # Draw header
        header_font = self.fonts.get('header', pygame.font.Font(None, 36))
        header_text = header_font.render("AI Recommendations", True, self.COLOR_HEADER)
        self.screen.blit(header_text, (x + padding, y + padding))
        
        current_y = y + padding + 50
        
        # Draw difficulty badge
        difficulty = recommendations.get("recommended_difficulty", "medium")
        self._render_difficulty_badge(difficulty, (x + padding, current_y))
        current_y += 60
        
        # Draw encouragement message
        message = recommendations.get("message", "Keep up the great work!")
        self._render_text_wrapped(
            message,
            (x + padding, current_y),
            panel_width - 2 * padding,
            self.fonts.get('body', pygame.font.Font(None, 28)),
            self.COLOR_TEXT
        )
        current_y += 80
        
        # Draw focus message
        focus_message = recommendations.get("focus_message", "")
        if focus_message:
            focus_font = self.fonts.get('small', pygame.font.Font(None, 24))
            focus_text = focus_font.render(f"Focus: {focus_message}", True, self.COLOR_TEXT)
            self.screen.blit(focus_text, (x + padding, current_y))
    
    def render_stats(self, stats: Dict, position: Tuple[int, int]) -> None:
        """Render child statistics panel.
        
        Args:
            stats: Dict with total_sessions, avg_accuracy, weak_areas, etc.
            position: (x, y) position for panel top-left corner
        """
        x, y = position
        panel_width = 600
        panel_height = 250
        padding = 20
        
        # Draw panel background
        panel_rect = pygame.Rect(x, y, panel_width, panel_height)
        pygame.draw.rect(self.screen, self.COLOR_PANEL, panel_rect)
        pygame.draw.rect(self.screen, self.COLOR_HEADER, panel_rect, 3)
        
        # Draw header
        header_font = self.fonts.get('header', pygame.font.Font(None, 36))
        header_text = header_font.render("Your Progress", True, self.COLOR_HEADER)
        self.screen.blit(header_text, (x + padding, y + padding))
        
        current_y = y + padding + 50
        
        # Draw total sessions
        body_font = self.fonts.get('body', pygame.font.Font(None, 28))
        total_sessions = stats.get("total_sessions", 0)
        sessions_text = body_font.render(f"Total Sessions: {total_sessions}", True, self.COLOR_TEXT)
        self.screen.blit(sessions_text, (x + padding, current_y))
        current_y += 40
        
        # Draw average accuracy with progress bar
        avg_accuracy = stats.get("avg_accuracy", 0.0)
        accuracy_text = body_font.render(f"Average Accuracy: {avg_accuracy*100:.1f}%", True, self.COLOR_TEXT)
        self.screen.blit(accuracy_text, (x + padding, current_y))
        current_y += 35
        
        # Render progress bar
        self._render_progress_bar(avg_accuracy, (x + padding, current_y), panel_width - 2 * padding)
        current_y += 50
        
        # Draw weak areas
        weak_areas = stats.get("weak_areas", [])
        if weak_areas:
            small_font = self.fonts.get('small', pygame.font.Font(None, 24))
            weak_text = small_font.render(f"Practice: {', '.join(weak_areas)}", True, self.COLOR_HARD)
            self.screen.blit(weak_text, (x + padding, current_y))
    
    def _render_difficulty_badge(self, difficulty: str, position: Tuple[int, int]) -> None:
        """Render color-coded difficulty badge.
        
        Args:
            difficulty: Difficulty level ("easy", "medium", "hard")
            position: (x, y) position for badge
        """
        x, y = position
        badge_width = 200
        badge_height = 50
        
        # Choose color based on difficulty
        if difficulty.lower() == "easy":
            color = self.COLOR_EASY
        elif difficulty.lower() == "hard":
            color = self.COLOR_HARD
        else:
            color = self.COLOR_MEDIUM
        
        # Draw badge
        badge_rect = pygame.Rect(x, y, badge_width, badge_height)
        pygame.draw.rect(self.screen, color, badge_rect, border_radius=10)
        
        # Draw text
        badge_font = self.fonts.get('body', pygame.font.Font(None, 28))
        text = badge_font.render(f"Try: {difficulty.capitalize()}", True, (255, 255, 255))
        text_rect = text.get_rect(center=badge_rect.center)
        self.screen.blit(text, text_rect)
    
    def _render_progress_bar(self, progress: float, position: Tuple[int, int], width: int) -> None:
        """Render progress bar for accuracy.
        
        Args:
            progress: Progress value (0.0 to 1.0)
            position: (x, y) position for progress bar
            width: Width of progress bar
        """
        x, y = position
        height = 30
        
        # Clamp progress to 0-1
        progress = max(0.0, min(1.0, progress))
        
        # Draw background
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, self.COLOR_PROGRESS_BG, bg_rect, border_radius=5)
        
        # Draw fill
        fill_width = int(width * progress)
        if fill_width > 0:
            fill_rect = pygame.Rect(x, y, fill_width, height)
            pygame.draw.rect(self.screen, self.COLOR_PROGRESS_FILL, fill_rect, border_radius=5)
        
        # Draw border
        pygame.draw.rect(self.screen, self.COLOR_TEXT, bg_rect, 2, border_radius=5)
    
    def render_connection_status(self, is_online: bool, position: Tuple[int, int], duration_ms: int = 2000) -> None:
        """Render connection status icon.
        
        Args:
            is_online: True if connected to API, False if offline
            position: (x, y) position for icon
            duration_ms: How long to display the icon (milliseconds)
        """
        x, y = position
        icon_size = 40
        
        # Choose color and symbol
        if is_online:
            color = self.COLOR_CLOUD
            symbol = "☁"  # Cloud icon
        else:
            color = self.COLOR_OFFLINE
            symbol = "📴"  # Offline icon
        
        # Draw background circle
        center = (x + icon_size // 2, y + icon_size // 2)
        pygame.draw.circle(self.screen, color, center, icon_size // 2)
        
        # Draw symbol
        icon_font = pygame.font.Font(None, 32)
        icon_text = icon_font.render(symbol, True, (255, 255, 255))
        icon_rect = icon_text.get_rect(center=center)
        self.screen.blit(icon_text, icon_rect)
    
    def _render_text_wrapped(self, text: str, position: Tuple[int, int], max_width: int, 
                            font: pygame.font.Font, color: Tuple[int, int, int]) -> None:
        """Render text with word wrapping.
        
        Args:
            text: Text to render
            position: (x, y) starting position
            max_width: Maximum width before wrapping
            font: Pygame font object
            color: Text color (R, G, B)
        """
        x, y = position
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surface = font.render(test_line, True, color)
            
            if test_surface.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Render lines
        for i, line in enumerate(lines):
            line_surface = font.render(line, True, color)
            self.screen.blit(line_surface, (x, y + i * font.get_height()))
