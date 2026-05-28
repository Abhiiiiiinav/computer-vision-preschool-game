"""
Unit Tests for Memory and Reading Game Undo Functionality
==========================================================
Tests the correctness properties of Undo/History stacks:
- MemoryGame: captures card flips, score, attempts, wrong counts.
- ReadingGame: captures tile placements, removals, score, mistakes.
- Empty history stack behavior.
"""

import sys
import os
import pytest
from unittest.mock import patch

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from modules.memory_game.memory_game import MemoryGame
from modules.reading.reading_game import ReadingGame

class TestMemoryGameUndo:
    """Tests the Undo functionality of the Memory Game."""

    def test_initial_state_empty_history(self):
        """Verify that history is empty at start and undo on empty is a no-op."""
        game = MemoryGame("test_child")
        game._setup_level()
        
        assert len(game.history) == 0
        
        # Undo on empty history should do nothing
        game._undo()
        assert len(game.history) == 0

    def test_single_card_flip_undo(self):
        """Verify that flipping a single card records state and can be undone."""
        game = MemoryGame("test_child")
        game._setup_level()
        
        # Initially playing
        game.state = game.STATE_PLAYING
        
        first_card = game.cards[0]
        # Simulate click on first card
        game._handle_click(first_card.rect.center)
        
        assert len(game.history) == 1
        assert game.first_pick == 0
        assert first_card.is_flipped or first_card.flip_target == 1.0
        assert game.total_flips == 1
        
        # Undo
        game._undo()
        
        assert len(game.history) == 0
        assert game.first_pick is None
        assert not first_card.is_flipped
        assert first_card.flip_target == 0.0
        assert game.total_flips == 0

    def test_two_card_flip_undo(self):
        """Verify that flipping two cards records state at both steps and can be undone step-by-step."""
        game = MemoryGame("test_child")
        game._setup_level()
        game.state = game.STATE_PLAYING
        
        card_a = game.cards[0]
        card_b = game.cards[1]
        
        # Ensure card_a and card_b are different cards
        assert card_a != card_b
        
        # First pick
        game._handle_click(card_a.rect.center)
        # Second pick
        game._handle_click(card_b.rect.center)
        
        assert len(game.history) == 2
        assert game.first_pick == 0
        assert game.second_pick == 1
        assert game.total_flips == 2
        
        # Undo second pick
        game._undo()
        assert len(game.history) == 1
        assert game.first_pick == 0
        assert game.second_pick is None
        assert game.total_flips == 1
        assert not card_b.is_flipped
        
        # Undo first pick
        game._undo()
        assert len(game.history) == 0
        assert game.first_pick is None
        assert game.second_pick is None
        assert game.total_flips == 0
        assert not card_a.is_flipped

    def test_odd_grid_unique_dummy_card(self):
        """Verify that odd-sized grids (like Level 4, 3x3) contain exactly 1 unique dummy card that is matched and not duplicated."""
        game = MemoryGame("test_child")
        
        # Level 4 is index 3: (3, 3, 4) -> 9 cards, 4 pairs, 1 dummy
        game.level = 3
        game._setup_level()
        
        assert len(game.cards) == 9
        
        # Check matched cards count and collect all card face IDs
        matched_cards = [c for c in game.cards if c.is_matched]
        assert len(matched_cards) == 1, "There must be exactly 1 dummy card marked as matched at start"
        
        dummy_card = matched_cards[0]
        dummy_face = dummy_card.face_id
        
        # Collect faces of all unmatched cards
        unmatched_cards = [c for c in game.cards if not c.is_matched]
        assert len(unmatched_cards) == 8, "There must be exactly 8 unmatched cards representing the 4 pairs"
        
        unmatched_faces = [c.face_id for c in unmatched_cards]
        
        # The dummy face must NOT appear anywhere in the unmatched cards
        assert dummy_face not in unmatched_faces, "Dummy card face must be unique and not duplicated among active pairs"
        
        # Each unmatched face ID must appear exactly twice
        face_counts = {}
        for f in unmatched_faces:
            face_counts[f] = face_counts.get(f, 0) + 1
        
        for face_id, count in face_counts.items():
            assert count == 2, f"Active pair with face ID {face_id} must have exactly 2 cards, but found {count}"


class TestReadingGameUndo:
    """Tests the Undo functionality of the Reading Game."""

    def test_initial_state_empty_history(self):
        """Verify that history is empty at start and undo on empty is a no-op."""
        game = ReadingGame("test_child")
        game._load_word()
        
        assert len(game.history) == 0
        
        # Undo on empty history should do nothing
        game._undo()
        assert len(game.history) == 0

    def test_place_tile_undo(self):
        """Verify that placing a letter tile records state and can be undone."""
        game = ReadingGame("test_child")
        game._load_word()
        game.state = game.STATE_PLAYING
        
        first_tile = game.tiles[0]
        original_rect = first_tile.rect.copy()
        
        # Place the first tile
        game._handle_click(first_tile.rect.center)
        
        assert len(game.history) == 1
        assert first_tile.placed
        assert first_tile.slot_index == 0
        assert game.slot_contents[0] == 0
        assert game.total_attempts == 1
        
        # Undo placement
        game._undo()
        
        assert len(game.history) == 0
        assert not first_tile.placed
        assert first_tile.slot_index == -1
        assert game.slot_contents[0] is None
        assert game.total_attempts == 0
        assert first_tile.rect == original_rect

    def test_multiple_placements_and_removal_undo(self):
        """Verify that multiple tile placements and slot removals can be undone step-by-step."""
        game = ReadingGame("test_child")
        game._load_word()
        game.state = game.STATE_PLAYING
        
        tile_a = game.tiles[0]
        tile_b = game.tiles[1]
        
        # 1. Place tile A
        game._handle_click(tile_a.rect.center)
        
        # 2. Place tile B
        game._handle_click(tile_b.rect.center)
        
        assert len(game.history) == 2
        assert tile_a.placed and tile_a.slot_index == 0
        assert tile_b.placed and tile_b.slot_index == 1
        assert game.slot_contents[0] == 0
        assert game.slot_contents[1] == 1
        
        # 3. Remove tile A from slot 0 by clicking slot 0
        game._handle_click(game.slots[0].center)
        
        assert len(game.history) == 3
        assert not tile_a.placed
        assert tile_b.placed
        assert game.slot_contents[0] is None
        assert game.slot_contents[1] == 1
        
        # Undo removal of A (reverts back to state after placing B)
        game._undo()
        assert len(game.history) == 2
        assert tile_a.placed and tile_a.slot_index == 0
        assert tile_b.placed and tile_b.slot_index == 1
        assert game.slot_contents[0] == 0
        assert game.slot_contents[1] == 1
        
        # Undo placing B (reverts back to state after placing A)
        game._undo()
        assert len(game.history) == 1
        assert tile_a.placed and tile_a.slot_index == 0
        assert not tile_b.placed
        assert game.slot_contents[0] == 0
        assert game.slot_contents[1] is None
        
        # Undo placing A (reverts back to starting empty board)
        game._undo()
        assert len(game.history) == 0
        assert not tile_a.placed
        assert not tile_b.placed
        assert game.slot_contents[0] is None
        assert game.slot_contents[1] is None
