"""Generate simple images (circles) and copy existing images to needed directories."""
import os
import shutil
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))

def make_circle(color, filename, directory, size=300):
    """Create a solid colored circle PNG."""
    os.makedirs(directory, exist_ok=True)
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    margin = 10
    # Draw black border
    draw.ellipse([margin, margin, size-margin, size-margin], fill=color, outline='black', width=4)
    filepath = os.path.join(directory, filename)
    img.save(filepath, 'PNG')
    print(f"  Created: {filepath}")

def copy_if_exists(src_dir, filename, dst_dir, dst_filename=None):
    """Copy a file from one directory to another."""
    if dst_filename is None:
        dst_filename = filename
    src = os.path.join(src_dir, filename)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, dst_filename)
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  Copied: {filename} -> {dst}")
        return True
    else:
        print(f"  NOT FOUND: {src}")
        return False

if __name__ == "__main__":
    # ── 1. Generate purple circle ──
    print("=== Generating color circles ===")
    colors_dir = os.path.join(BASE, "assets", "images", "colors")
    make_circle((128, 0, 128), "purple_circle.png", colors_dir)

    # ── 2. Create missing directories ──
    print("\n=== Creating directories ===")
    for d in ["assets/cards", "assets/faces", "assets/words"]:
        full = os.path.join(BASE, d)
        os.makedirs(full, exist_ok=True)
        print(f"  Dir: {full}")

    # ── 3. Copy existing images from subfolders to assets/images/ root for Who's That ──
    print("\n=== Copying existing subfolder images to assets/images/ root ===")
    images_root = os.path.join(BASE, "assets", "images")
    animals_dir = os.path.join(images_root, "animals")
    fruits_dir = os.path.join(images_root, "Fruits")
    vegs_dir = os.path.join(images_root, "vegetables")

    # Animals that exist in subfolders
    for f in ["giraffe.png", "shark.png", "tiger.png", "rabbit.png",
              "cat.png", "lion.png", "elephant.png", "monkey.png",
              "fish.png", "whale.png", "horse.png", "dog.png",
              "bear.png", "duck.png", "frog.png", "goat.png",
              "kangaroo.png", "panda.png", "penguin.png", "pig.png",
              "sheep.png", "bat.png", "bee.png", "butterfly.png", "rat.png"]:
        copy_if_exists(animals_dir, f, images_root)

    # Fruits that exist in subfolders
    for f in ["cherry.png", "pear.png", "blueberry.png", "apple.png",
              "banana.png", "orange.png", "strawberry.png", "grapes.png"]:
        copy_if_exists(fruits_dir, f, images_root)

    # Vegetables
    for f in ["carrot.png", "potato.png", "tomato.png"]:
        copy_if_exists(vegs_dir, f, images_root)

    # ── 4. Copy blueberry from Fruits to images root for Grab & Sort ──
    copy_if_exists(fruits_dir, "blueberry.png", images_root)

    print("\nDone with simple generation and copies!")
