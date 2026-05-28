# core/milestone_registry.py
"""
Milestone Registry
===================
Defines all 15 developmental milestones across 5 domains.
Each milestone maps to an ECCE (India) or CDC (US) framework reference.

Each milestone has:
    id:          unique string, used as the key in the child's profile
    name:        short display name (the "badge" name)
    description: what the child had to do to earn it
    module:      which module produces this milestone
    domain:      which of the 5 developmental domains it belongs to
    ecce_ref:    the ECCE / CDC framework skill it maps to
"""

MILESTONES = [

    # ---- Gross Motor / Pose Matching ----
    {
        "id":          "pose_first_hold",
        "name":        "Body Balancer",
        "description": "Held a pose for 3 seconds for the first time",
        "module":      "pose_matching",
        "domain":      "gross_motor",
        "ecce_ref":    "ECCE PSE 2.1 — maintains balance and body control",
    },
    {
        "id":          "pose_five_streak",
        "name":        "Yoga Star",
        "description": "Successfully held 5 different poses in one session",
        "module":      "pose_matching",
        "domain":      "gross_motor",
        "ecce_ref":    "ECCE PSE 2.3 — coordinates body movements with intention",
    },
    {
        "id":          "pose_hard_level",
        "name":        "Movement Master",
        "description": "Completed a pose at difficulty level 7 or above",
        "module":      "pose_matching",
        "domain":      "gross_motor",
        "ecce_ref":    "CDC 4yr — stands on one foot for 2 seconds",
    },

    # ---- Cognitive / Memory ----
    {
        "id":          "memory_first_match",
        "name":        "Memory Spark",
        "description": "Matched their first card pair",
        "module":      "memory_game",
        "domain":      "cognitive",
        "ecce_ref":    "ECCE CL 1.1 — demonstrates working memory",
    },
    {
        "id":          "memory_perfect_round",
        "name":        "Perfect Memory",
        "description": "Completed a round with zero wrong flips",
        "module":      "memory_game",
        "domain":      "cognitive",
        "ecce_ref":    "ECCE CL 1.3 — sustains attention to complete a task",
    },
    {
        "id":          "memory_six_pairs",
        "name":        "Card Champion",
        "description": "Matched 6 or more pairs in a single session",
        "module":      "memory_game",
        "domain":      "cognitive",
        "ecce_ref":    "CDC 5yr — recalls parts of a story, remembers sequences",
    },

    # ---- Language / Reading ----
    {
        "id":          "reading_ten_words",
        "name":        "Word Explorer",
        "description": "Correctly identified 10 words across any sessions",
        "module":      "reading",
        "domain":      "language",
        "ecce_ref":    "ECCE LL 1.2 — recognises familiar words in print",
    },
    {
        "id":          "reading_phonics_unlock",
        "name":        "Sound Detective",
        "description": "Reached reading difficulty level 4 — phonics mode unlocked",
        "module":      "reading",
        "domain":      "language",
        "ecce_ref":    "ECCE LL 2.1 — shows awareness of sounds in words",
    },
    {
        "id":          "reading_all_categories",
        "name":        "Word World",
        "description": "Correctly identified words from all 5 categories",
        "module":      "reading",
        "domain":      "language",
        "ecce_ref":    "CDC 4yr — knows names of familiar animals and objects",
    },

    # ---- Fine Motor / Grab and Sort ----
    {
        "id":          "grabsort_first_correct",
        "name":        "Sorter",
        "description": "Made their first correct sort",
        "module":      "grab_sort",
        "domain":      "fine_motor",
        "ecce_ref":    "ECCE PSE 1.1 — uses hands to manipulate objects with control",
    },
    {
        "id":          "grabsort_80_accuracy",
        "name":        "Sorting Pro",
        "description": "Achieved 80% or above accuracy in a single session",
        "module":      "grab_sort",
        "domain":      "fine_motor",
        "ecce_ref":    "ECCE PSE 1.3 — demonstrates hand-eye coordination",
    },
    {
        "id":          "grabsort_hard_sort",
        "name":        "Triple Sorter",
        "description": "Correctly sorted by colour, shape, AND size simultaneously",
        "module":      "grab_sort",
        "domain":      "fine_motor",
        "ecce_ref":    "CDC 5yr — sorts objects by two attributes",
    },

    # ---- Social-Emotional / Empathy ----
    {
        "id":          "empathy_all_four",
        "name":        "Emotion Expert",
        "description": "Correctly identified all 4 emotions in one session",
        "module":      "empathy_training",
        "domain":      "social_emotional",
        "ecce_ref":    "ECCE SEL 1.2 — names and recognises basic emotions",
    },
    {
        "id":          "empathy_ten_streak",
        "name":        "Empathy Champion",
        "description": "10 correct emotion identifications in a row",
        "module":      "empathy_training",
        "domain":      "social_emotional",
        "ecce_ref":    "ECCE SEL 2.1 — shows awareness of others feelings",
    },
    {
        "id":          "empathy_webcam_layer",
        "name":        "Feeling Maker",
        "description": "Made the correct facial expression when asked",
        "module":      "empathy_training",
        "domain":      "social_emotional",
        "ecce_ref":    "CDC 4yr — expresses a wide range of emotions",
    },
]

# Quick lookup by id
MILESTONE_BY_ID = {m["id"]: m for m in MILESTONES}
