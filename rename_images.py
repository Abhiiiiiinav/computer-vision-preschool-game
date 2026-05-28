"""
Rename WhatsApp images to proper names matching the JSON question files.
Each image was visually identified and mapped to its correct name.
"""
import os
import shutil

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "images")

# ── FRUITS ──
fruits_dir = os.path.join(BASE, "Fruits")
fruit_renames = {
    "WhatsApp Image 2026-04-05 at 13.28.51.jpeg": "apple.png",
    "WhatsApp Image 2026-04-05 at 13.28.50.jpeg": "banana.png",
    "WhatsApp Image 2026-04-05 at 13.28.47 (1).jpeg": "orange.png",
    "WhatsApp Image 2026-04-05 at 13.28.51 (1).jpeg": "mango.png",
    "WhatsApp Image 2026-04-05 at 13.28.49.jpeg": "grapes.png",
    "WhatsApp Image 2026-04-05 at 13.28.50 (1).jpeg": "watermelon.png",
    "WhatsApp Image 2026-04-05 at 13.28.48.jpeg": "strawberry.png",
    "WhatsApp Image 2026-04-05 at 13.28.49 (1).jpeg": "pineapple.png",
    "WhatsApp Image 2026-04-05 at 13.28.47.jpeg": "pomegranate.png",
    # Extra images not in JSON but renamed for potential future use
    "WhatsApp Image 2026-04-05 at 13.28.50 (2).jpeg": "kiwi.png",
    "WhatsApp Image 2026-04-05 at 13.28.41 (1).jpeg": "blueberry.png",
    "WhatsApp Image 2026-04-05 at 13.28.48 (1).jpeg": "cherry.png",
    "WhatsApp Image 2026-04-05 at 13.28.48 (2).jpeg": "pear.png",
    "WhatsApp Image 2026-04-05 at 13.28.40 (1).jpeg": "custard_apple.png",
    "WhatsApp Image 2026-04-05 at 13.28.40.jpeg": "cashew.png",
    "WhatsApp Image 2026-04-05 at 13.28.41.jpeg": "dragonfruit.png",
}

# ── ANIMALS ──
animals_dir = os.path.join(BASE, "animals")
animal_renames = {
    "WhatsApp Image 2026-04-05 at 13.37.28.jpeg": "cat.png",
    "WhatsApp Image 2026-04-05 at 13.37.26 (1).jpeg": "horse.png",
    "WhatsApp Image 2026-04-05 at 13.37.26.jpeg": "lion.png",
    "WhatsApp Image 2026-04-05 at 13.37.27.jpeg": "tiger.png",
    "WhatsApp Image 2026-04-05 at 13.37.25 (2).jpeg": "elephant.png",
    "WhatsApp Image 2026-04-05 at 13.37.22.jpeg": "monkey.png",
    "WhatsApp Image 2026-04-05 at 13.37.23.jpeg": "fish.png",
    "WhatsApp Image 2026-04-05 at 13.37.23 (1).jpeg": "whale.png",
    # Extra animals not in JSON but renamed for potential future use
    "WhatsApp Image 2026-04-05 at 13.37.24.jpeg": "kangaroo.png",
    "WhatsApp Image 2026-04-05 at 13.37.25 (1).jpeg": "giraffe.png",
    "WhatsApp Image 2026-04-05 at 13.37.24 (1).jpeg": "panda.png",
    "WhatsApp Image 2026-04-05 at 13.37.25.jpeg": "shark.png",
    "WhatsApp Image 2026-04-05 at 13.37.27 (1).jpeg": "sheep.png",
    "WhatsApp Image 2026-04-05 at 13.37.27 (2).jpeg": "rabbit.png",
    "WhatsApp Image 2026-04-05 at 13.37.29 (1).jpeg": "rabbit2.png",
    "WhatsApp Image 2026-04-05 at 13.37.29.jpeg": "goat.png",
    "WhatsApp Image 2026-04-05 at 13.37.28 (1).jpeg": "horse2.png",
}

# ── VEGETABLES ──
vegs_dir = os.path.join(BASE, "vegetables")
veg_renames = {
    "WhatsApp Image 2026-04-05 at 13.45.28.jpeg": "carrot.png",
    "WhatsApp Image 2026-04-05 at 13.45.31.jpeg": "potato.png",
    "WhatsApp Image 2026-04-05 at 13.45.41.jpeg": "tomato.png",
    "WhatsApp Image 2026-04-05 at 13.45.31 (1).jpeg": "onion.png",
    "WhatsApp Image 2026-04-05 at 13.45.30 (2).jpeg": "broccoli.png",
    "WhatsApp Image 2026-04-05 at 13.45.42.jpeg": "cabbage.png",
    "WhatsApp Image 2026-04-05 at 13.45.29.jpeg": "cucumber.png",
    "WhatsApp Image 2026-04-05 at 13.45.28 (1).jpeg": "beetroot.png",
    "WhatsApp Image 2026-04-05 at 13.45.28 (2).jpeg": "radish.png",
    # Extra vegetables not in JSON but renamed for potential future use
    "WhatsApp Image 2026-04-05 at 13.45.29 (1).jpeg": "okra.png",
    "WhatsApp Image 2026-04-05 at 13.45.30 (1).jpeg": "capsicum_yellow.png",
    "WhatsApp Image 2026-04-05 at 13.45.30.jpeg": "capsicum.png",
}

# ── COLORS ──
colors_dir = os.path.join(BASE, "colors")
color_renames = {
    "WhatsApp Image 2026-04-05 at 13.41.06 (2).jpeg": "red_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.06.jpeg": "blue_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.07.jpeg": "yellow_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.03.jpeg": "green_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.05.jpeg": "orange_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.04 (2).jpeg": "pink_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.04.jpeg": "brown_circle.png",
    # Extra colors not in JSON but renamed for potential future use
    "WhatsApp Image 2026-04-05 at 13.41.06 (1).jpeg": "green_circle_bordered.png",
    "WhatsApp Image 2026-04-05 at 13.41.04 (1).jpeg": "white_circle.png",
    "WhatsApp Image 2026-04-05 at 13.41.05 (1).jpeg": "black_circle.png",
}

# We also need purple_circle.png - the colors JSON references it.
# There's no purple circle image provided, so we'll note that as missing.

def process_renames(directory, renames, category_name):
    """Copy files with new names in the given directory."""
    count = 0
    missing = 0
    for old_name, new_name in renames.items():
        src = os.path.join(directory, old_name)
        dst = os.path.join(directory, new_name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  OK  {category_name}: {old_name}  ->  {new_name}")
            count += 1
        else:
            print(f"  MISS {category_name}: {old_name}")
            missing += 1
    return count, missing


if __name__ == "__main__":
    print("=" * 60)
    print("Renaming images to match JSON question files")
    print("=" * 60)
    
    total_ok = 0
    total_miss = 0
    
    for cat_name, cat_dir, cat_renames in [
        ("Fruits", fruits_dir, fruit_renames),
        ("Animals", animals_dir, animal_renames),
        ("Vegetables", vegs_dir, veg_renames),
        ("Colors", colors_dir, color_renames),
    ]:
        print(f"\n--- {cat_name} ({cat_dir}) ---")
        ok, miss = process_renames(cat_dir, cat_renames, cat_name)
        total_ok += ok
        total_miss += miss
    
    print(f"\n{'=' * 60}")
    print(f"Total: {total_ok} renamed, {total_miss} missing source files")
    
    # Show which JSON-referenced images are still missing
    print(f"\n--- Checking JSON-required images ---")
    json_required = {
        "Fruits": {
            "dir": fruits_dir,
            "files": ["apple.png", "banana.png", "orange.png", "mango.png",
                      "grapes.png", "watermelon.png", "strawberry.png",
                      "pineapple.png", "kiwi.png", "pomegranate.png"],
        },
        "Animals": {
            "dir": animals_dir,
            "files": ["dog.png", "cat.png", "horse.png", "elephant.png",
                      "lion.png", "monkey.png", "tiger.png", "fish.png",
                      "whale.png", "bear.png", "duck.png", "frog.png",
                      "giraffe.png", "goat.png", "panda.png", "penguin.png",
                      "rabbit.png", "shark.png", "sheep.png"],
        },
        "Vegetables": {
            "dir": vegs_dir,
            "files": ["carrot.png", "potato.png", "tomato.png", "onion.png",
                      "spinach.png", "broccoli.png", "cabbage.png",
                      "cucumber.png", "brinjal.png", "beetroot.png", "radish.png"],
        },
        "Colors": {
            "dir": colors_dir,
            "files": ["red_circle.png", "blue_circle.png", "yellow_circle.png",
                      "green_circle.png", "orange_circle.png", "pink_circle.png",
                      "brown_circle.png", "purple_circle.png"],
        },
    }
    
    all_good = True
    for cat, info in json_required.items():
        for fname in info["files"]:
            fpath = os.path.join(info["dir"], fname)
            if os.path.exists(fpath):
                print(f"  FOUND  {cat}/{fname}")
            else:
                print(f"  MISSING {cat}/{fname}  <-- NEEDED BY JSON")
                all_good = False
    
    if all_good:
        print("\nAll JSON-required images are present!")
    else:
        print("\nSome JSON-required images are still missing (see above).")
