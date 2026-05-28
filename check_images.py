"""Check which images from the master list are present vs missing."""
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# All required images grouped by module and directory
REQUIRED = {
    # ── MODULE 1: Ball Tracking (assets/images/) ──
    "Ball Tracking - Animals": {
        "dir": os.path.join(BASE, "assets", "images", "animals"),
        "files": ["dog.png","cat.png","horse.png","elephant.png","lion.png",
                  "tiger.png","monkey.png","fish.png","whale.png","bear.png",
                  "duck.png","frog.png","giraffe.png","goat.png","kangaroo.png",
                  "panda.png","penguin.png","pig.png","rabbit.png","shark.png",
                  "sheep.png","bat.png","bee.png","butterfly.png","rat.png"]
    },
    "Ball Tracking - Colors": {
        "dir": os.path.join(BASE, "assets", "images", "colors"),
        "files": ["red_circle.png","blue_circle.png","yellow_circle.png",
                  "green_circle.png","orange_circle.png","purple_circle.png",
                  "pink_circle.png","brown_circle.png"]
    },
    "Ball Tracking - Fruits": {
        "dir": os.path.join(BASE, "assets", "images", "Fruits"),
        "files": ["apple.png","banana.png","orange.png","mango.png",
                  "grapes.png","watermelon.png","strawberry.png",
                  "pineapple.png","kiwi.png","pomegranate.png"]
    },
    "Ball Tracking - Vegetables": {
        "dir": os.path.join(BASE, "assets", "images", "vegetables"),
        "files": ["carrot.png","potato.png","tomato.png","onion.png",
                  "spinach.png","broccoli.png","cabbage.png","cucumber.png",
                  "brinjal.png","beetroot.png","radish.png"]
    },

    # ── MODULE 2: Grab & Sort NEW (assets/images/) ──
    "Grab Sort - Sorting Colors": {
        "dir": os.path.join(BASE, "assets", "images"),
        "files": ["fire_truck.png","sky.png","ocean.png","blueberry.png",
                  "sun.png","lemon.png","rose.png"]
    },
    "Grab Sort - Sorting Animals": {
        "dir": os.path.join(BASE, "assets", "images", "animals"),
        "files": ["rabbit.png"]
    },
    "Grab Sort - Sorting Vegetables": {
        "dir": os.path.join(BASE, "assets", "images", "vegetables"),
        "files": ["lettuce.png","kale.png"]
    },

    # ── MODULE 3: Memory Game (assets/cards/) ──
    "Memory Game": {
        "dir": os.path.join(BASE, "assets", "cards"),
        "files": ["cat.png","dog.png","frog.png","lion.png","penguin.png",
                  "butterfly.png","flower.png","apple.png","banana.png",
                  "star.png","balloon.png","car.png","house.png",
                  "rainbow.png","music.png","pizza.png","ball.png",
                  "bee.png","moon.png","heart.png"]
    },

    # ── MODULE 4: Empathy Training (assets/faces/) ──
    "Empathy Training": {
        "dir": os.path.join(BASE, "assets", "faces"),
        "files": ["happy.png","sad.png","angry.png","scared.png",
                  "worried.png","nervous.png","proud.png","hurt.png",
                  "excited.png","sorry.png","caring.png"]
    },

    # ── MODULE 5: Reading (assets/words/) ──
    "Reading": {
        "dir": os.path.join(BASE, "assets", "words"),
        "files": ["cat.png","dog.png","sun.png","cup.png","bus.png",
                  "hat.png","pig.png","bed.png","bat.png","fan.png",
                  "fish.png","book.png","tree.png","moon.png","duck.png",
                  "cake.png","frog.png","star.png","ship.png","bear.png",
                  "apple.png","house.png","water.png","train.png",
                  "mouse.png","cloud.png","lemon.png","horse.png",
                  "plant.png","smile.png"]
    },

    # ── MODULE 6: Who's That? NEW (assets/images/) ──
    "Whos That": {
        "dir": os.path.join(BASE, "assets", "images"),
        "files": ["giraffe.png","zebra.png","firefighter.png","police.png",
                  "doctor.png","teacher.png","hamster.png","pear.png",
                  "duck.png","nurse.png","chef.png","ladybug.png",
                  "ant.png","tiger.png","bear.png","wolf.png","corn.png",
                  "owl.png","parrot.png","burger.png","pasta.png",
                  "sandwich.png","bird.png","dragonfly.png","principal.png",
                  "librarian.png","coach.png","shark.png","cherry.png",
                  "raspberry.png","grape.png","cloud.png","lightning.png",
                  "sunset.png","bush.png","grass.png"]
    },
}

found_total = 0
missing_total = 0
found_list = []
missing_list = []

for section, info in REQUIRED.items():
    d = info["dir"]
    files = info["files"]
    # Also check subdirectories for images that might be in category folders
    for f in files:
        path = os.path.join(d, f)
        if os.path.exists(path):
            found_total += 1
            found_list.append(f"{section}: {f}")
        else:
            missing_total += 1
            missing_list.append(f"{section}: {f}  (dir: {d})")

print("=" * 60)
print(f"FOUND: {found_total}  |  MISSING: {missing_total}")
print("=" * 60)

print(f"\n--- FOUND ({found_total}) ---")
for item in found_list:
    print(f"  [OK] {item}")

print(f"\n--- MISSING ({missing_total}) ---")
for item in missing_list:
    print(f"  [!!] {item}")
