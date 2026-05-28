# core/difficulty_params.py
"""
Difficulty Parameter Table
===========================
Translates a difficulty level (1.0–10.0) into concrete game parameters
for each module. All modules import this file and look up their
parameters here. You can tune any of these numbers without touching
the module code.

Usage:
    from core.difficulty_params import get_params
    params = get_params("grab_sort", 4.5)
    # => {"cards_per_round": 6, "sort_attributes": 2, ...}
"""


def get_params(module_name, level):
    """
    Given a module name and a difficulty level (1.0–10.0),
    return a dictionary of concrete game parameters.
    """
    # Round to nearest 0.5 for cleaner lookup
    level = round(level * 2) / 2

    params = {

        "grab_sort": {
            # How many cards are on screen at once
            "cards_per_round":     max(2, min(9, int(2 + level))),
            # Number of attributes the child must sort by simultaneously
            # 1 = colour only, 2 = colour + shape, 3 = colour + shape + size
            "sort_attributes":     1 if level < 4 else (2 if level < 7 else 3),
            # Time limit in seconds per round (None = no limit)
            "time_limit_seconds":  None if level < 3 else max(10, int(60 - level * 4)),
            # Minimum confidence for a drop to register
            "drop_confidence":     0.60 if level < 5 else 0.70,
        },

        "memory_game": {
            # Number of pairs on the grid
            "num_pairs":           max(3, min(12, int(3 + level))),
            # How long a non-matching pair stays face-up before flipping back (seconds)
            "reveal_duration":     max(0.8, 2.0 - level * 0.1),
            # Whether to add a distractor card that has no pair
            "distractor_card":     level >= 7,
        },

        "pose_matching": {
            # How many seconds the child must hold the pose
            "hold_duration":       max(1.0, min(5.0, 1.0 + level * 0.4)),
            # Match score threshold — higher means the pose must be more accurate
            "match_threshold":     max(0.70, min(0.92, 0.70 + level * 0.022)),
            # Number of poses per round
            "poses_per_round":     max(3, min(10, int(3 + level * 0.7))),
        },

        "empathy_training": {
            # Number of emotions in play (starts with 2 easy ones, adds harder ones)
            "num_emotions":        min(4, max(2, int(2 + level / 3.5))),
            # Whether facial expression matching (webcam layer) is enabled
            "webcam_layer":        level >= 5,
            # Flash duration in seconds before answer buttons appear
            "flash_duration":      max(0.3, 1.5 - level * 0.1),
        },

        "reading": {
            # Category complexity: 1 = animals/colours, 2 = adds food/body, 3 = adds actions
            "category_complexity": max(1, min(3, int(1 + level / 3.5))),
            # Whether phonics breakdown is shown
            "phonics_enabled":     level >= 4,
            # Number of distractor images in word-picture matching
            "distractors":         min(4, max(1, int(1 + level / 3))),
        },

    }

    return params.get(module_name, {})
