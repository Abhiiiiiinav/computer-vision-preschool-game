"""
Grab & Sort Game Module — Advanced Hand Tracking Version
=========================================================
Enhanced drag-and-drop classification game using OpenCV hand tracking.
Features multiple sorting challenges (color, shape, size) with TTS feedback.

Usage:
    from modules.grab_sort.grab_sort_advanced import run
    metrics = run(child_id="child_001")
"""

import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector
import numpy as np
import random
import time
from typing import Optional, Dict, List, Tuple

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("[GrabSort] pyttsx3 not available - running in silent mode")


# ─── CHALLENGES & DATA ────────────────────────────────────
CHALLENGES = [
    {
        "instruction": "Sort by COLOUR",
        "attribute": "color",
        "trays": [
            {"label": "Red", "match": "red", "bg": (60, 60, 200)},
            {"label": "Blue", "match": "blue", "bg": (200, 60, 60)},
            {"label": "Green", "match": "green", "bg": (60, 180, 60)},
        ],
    },
    {
        "instruction": "Sort by SHAPE",
        "attribute": "shape",
        "trays": [
            {"label": "Circle", "match": "circle", "bg": (160, 100, 200)},
            {"label": "Square", "match": "square", "bg": (200, 160, 60)},
            {"label": "Triangle", "match": "triangle", "bg": (60, 180, 200)},
        ],
    },
    {
        "instruction": "Sort by SIZE",
        "attribute": "size",
        "trays": [
            {"label": "Small", "match": "small", "bg": (200, 120, 60)},
            {"label": "Medium", "match": "medium", "bg": (60, 120, 200)},
            {"label": "Large", "match": "large", "bg": (60, 200, 160)},
        ],
    },
]

ITEM_POOL = [
    {"label": "Red Circle S", "color": "red", "shape": "circle", "size": "small", "draw_color": (60, 60, 200)},
    {"label": "Blue Square M", "color": "blue", "shape": "square", "size": "medium", "draw_color": (200, 60, 60)},
    {"label": "Green Triangle L", "color": "green", "shape": "triangle", "size": "large", "draw_color": (60, 180, 60)},
    {"label": "Red Square L", "color": "red", "shape": "square", "size": "large", "draw_color": (60, 60, 200)},
    {"label": "Blue Circle S", "color": "blue", "shape": "circle", "size": "small", "draw_color": (200, 60, 60)},
    {"label": "Green Square M", "color": "green", "shape": "square", "size": "medium", "draw_color": (60, 180, 60)},
    {"label": "Red Triangle M", "color": "red", "shape": "triangle", "size": "medium", "draw_color": (60, 60, 200)},
    {"label": "Blue Triangle L", "color": "blue", "shape": "triangle", "size": "large", "draw_color": (200, 60, 60)},
    {"label": "Green Circle S", "color": "green", "shape": "circle", "size": "small", "draw_color": (60, 180, 60)},
]


# ─── DRAG CARD CLASS ──────────────────────────────────────
class DragCard:
    """A draggable card representing a sortable item."""
    
    CARD_W = 160
    CARD_H = 100

    def __init__(self, pos_center: list, item: dict):
        self.pos_center = pos_center
        self.item = item
        self.sorted = False
        self.wrong_flash = 0

    def update(self, cursor: list):
        """Move card to cursor if cursor is inside it."""
        if self.sorted:
            return
        cx, cy = self.pos_center
        hw, hh = self.CARD_W // 2, self.CARD_H // 2
        if cx - hw < cursor[0] < cx + hw and cy - hh < cursor[1] < cy + hh:
            self.pos_center = [cursor[0], cursor[1]]

    def draw(self, canvas: np.ndarray):
        """Draw card with shape symbol and label."""
        cx, cy = self.pos_center
        hw, hh = self.CARD_W // 2, self.CARD_H // 2
        x1, y1 = cx - hw, cy - hh
        x2, y2 = cx + hw, cy + hh
        
        color = (100, 200, 100) if self.sorted else self.item["draw_color"]
        
        if self.wrong_flash > 0:
            color = (60, 60, 220)
            self.wrong_flash -= 1

        # Draw card background
        overlay = canvas.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, cv2.FILLED)
        cv2.addWeighted(overlay, 0.55, canvas, 0.45, 0, canvas)
        
        # Rounded corners
        cvzone.cornerRect(canvas, (x1, y1, self.CARD_W, self.CARD_H), 15, rt=0)

        # Draw shape symbol
        mid_x, mid_y = cx, cy - 10
        shape = self.item["shape"]
        sz = self.item["size"]
        radius = 18 if sz == "small" else (26 if sz == "medium" else 34)
        
        if shape == "circle":
            cv2.circle(canvas, (mid_x, mid_y), radius, (255, 255, 255), 2)
        elif shape == "square":
            cv2.rectangle(canvas, (mid_x - radius, mid_y - radius),
                         (mid_x + radius, mid_y + radius), (255, 255, 255), 2)
        elif shape == "triangle":
            pts = np.array([
                [mid_x, mid_y - radius],
                [mid_x - radius, mid_y + radius],
                [mid_x + radius, mid_y + radius],
            ])
            cv2.polylines(canvas, [pts], True, (255, 255, 255), 2)

        # Label
        label = self.item["label"]
        cv2.putText(canvas, label, (x1 + 6, y2 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)


# ─── DROP TRAY CLASS ──────────────────────────────────────
class DropTray:
    """Target tray for sorting cards."""
    
    TRAY_W = 220
    TRAY_H = 120

    def __init__(self, pos_center: list, tray_config: dict):
        self.pos_center = pos_center
        self.config = tray_config

    def contains(self, point: list) -> bool:
        """Check if point is inside tray."""
        cx, cy = self.pos_center
        hw, hh = self.TRAY_W // 2, self.TRAY_H // 2
        return cx - hw < point[0] < cx + hw and cy - hh < point[1] < cy + hh

    def draw(self, canvas: np.ndarray, highlight: bool = False):
        """Draw tray with optional highlight."""
        cx, cy = self.pos_center
        hw, hh = self.TRAY_W // 2, self.TRAY_H // 2
        x1, y1 = cx - hw, cy - hh
        
        color = self.config["bg"]
        if highlight:
            color = tuple(min(255, c + 60) for c in color)

        overlay = canvas.copy()
        cv2.rectangle(overlay, (x1, y1), (cx + hw, cy + hh), color, cv2.FILLED)
        cv2.addWeighted(overlay, 0.45, canvas, 0.55, 0, canvas)
        
        cvzone.cornerRect(canvas, (x1, y1, self.TRAY_W, self.TRAY_H), 20, rt=0)

        # Label
        cv2.putText(canvas, self.config["label"], (cx - 50, cy + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)


# ─── MAIN GAME CLASS ──────────────────────────────────────
class GrabSortAdvanced:
    """Advanced Grab & Sort game with hand tracking."""
    
    SCREEN_W = 1280
    SCREEN_H = 720
    PINCH_THRESHOLD = 60
    CARDS_PER_ROUND = 6
    ROUNDS_PER_SESSION = 3

    def __init__(self, child_id: str = "demo_child"):
        self.child_id = child_id
        
        # Camera setup - raise error if camera not available
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                raise RuntimeError("Camera not accessible")
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        except Exception as e:
            raise ImportError(f"Camera initialization failed: {e}") from e
        
        # Hand detector
        self.detector = HandDetector(detectionCon=0.8, maxHands=1)
        
        # TTS
        self.tts = self._init_tts()
        
        # Session tracking
        self.session_start = time.time()
        self.total_correct = 0
        self.total_wrong = 0
        self.round_number = 0
        self.drop_times = []
        
        # Round state
        self.challenge = None
        self.cards = []
        self.trays = []
        self.round_start = 0

    def _init_tts(self):
        """Initialize text-to-speech engine."""
        if not TTS_AVAILABLE:
            return None
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 145)
            engine.setProperty("volume", 0.9)
            return engine
        except Exception:
            print("[TTS] Initialization failed")
            return None

    def _speak(self, text: str):
        """Speak text using TTS."""
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception:
                pass

    def _start_round(self):
        """Setup new round with cards and trays."""
        self.round_number += 1
        self.challenge = random.choice(CHALLENGES)
        
        # Create cards
        items = random.choices(ITEM_POOL, k=self.CARDS_PER_ROUND)
        positions = []
        cols = 3
        for i in range(len(items)):
            col = i % cols
            row = i // cols
            x = 200 + col * 320
            y = 130 + row * 150
            positions.append([x, y])
        
        self.cards = [DragCard(pos, item) for pos, item in zip(positions, items)]
        
        # Create trays
        tray_configs = self.challenge["trays"]
        n = len(tray_configs)
        spacing = self.SCREEN_W // (n + 1)
        self.trays = [DropTray([spacing * (i + 1), 630], cfg)
                     for i, cfg in enumerate(tray_configs)]
        
        self.round_start = time.time()
        instruction = self.challenge["instruction"]
        self._speak(instruction)
        print(f"\n[Round {self.round_number}] {instruction}")

    def _check_drops(self):
        """Check if any card has been dropped in a tray."""
        attribute = self.challenge["attribute"]
        
        for card in self.cards:
            if card.sorted:
                continue
                
            for tray in self.trays:
                if tray.contains(card.pos_center):
                    card_value = card.item[attribute]
                    tray_match = tray.config["match"]
                    
                    if card_value == tray_match:
                        # Correct
                        card.sorted = True
                        self.total_correct += 1
                        elapsed = time.time() - self.round_start
                        self.drop_times.append(round(elapsed, 2))
                        self._speak("Well done!")
                        print(f"  [CORRECT] {card.item['label']} → {tray.config['label']}")
                    else:
                        # Wrong
                        card.wrong_flash = 12
                        card.pos_center = [640, 280]
                        self.total_wrong += 1
                        self._speak("Try again!")
                        print(f"  [WRONG] {card.item['label']} → {tray.config['label']}")
                    break

    def _draw_hud(self, frame: np.ndarray):
        """Draw HUD with instructions and score."""
        banner = frame.copy()
        cv2.rectangle(banner, (0, 0), (self.SCREEN_W, 60), (30, 30, 30), cv2.FILLED)
        cv2.addWeighted(banner, 0.6, frame, 0.4, 0, frame)
        
        instruction = self.challenge["instruction"] if self.challenge else ""
        cv2.putText(frame, instruction, (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
        
        score_text = f"Correct: {self.total_correct}   Wrong: {self.total_wrong}   Round: {self.round_number}/{self.ROUNDS_PER_SESSION}"
        cv2.putText(frame, score_text, (750, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 230, 200), 1, cv2.LINE_AA)

    def _draw_pinch_indicator(self, frame: np.ndarray, cursor: list, pinching: bool):
        """Draw cursor indicator."""
        color = (0, 255, 0) if pinching else (200, 200, 200)
        cv2.circle(frame, tuple(cursor), 10, color, cv2.FILLED)
        cv2.circle(frame, tuple(cursor), 10, (255, 255, 255), 1)

    def _draw_round_complete(self, frame: np.ndarray):
        """Draw round complete overlay."""
        overlay = frame.copy()
        cv2.rectangle(overlay, (300, 200), (980, 520), (20, 120, 60), cv2.FILLED)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        
        cv2.putText(frame, "Round Complete!", (340, 310),
                   cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 255), 3, cv2.LINE_AA)
        
        correct_in_round = sum(1 for c in self.cards if c.sorted)
        cv2.putText(frame, f"Sorted correctly: {correct_in_round} / {self.CARDS_PER_ROUND}",
                   (370, 380), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (180, 255, 180), 2, cv2.LINE_AA)
        
        cv2.putText(frame, "Get ready for next round...", (400, 440),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 1, cv2.LINE_AA)

    def _end_session(self) -> dict:
        """Calculate and return final metrics."""
        duration = round(time.time() - self.session_start, 1)
        accuracy = round(self.total_correct / max(1, self.total_correct + self.total_wrong) * 100, 1)
        avg_drop_time = round(sum(self.drop_times) / max(1, len(self.drop_times)), 2)
        
        metrics = {
            "objects_sorted": self.total_correct + self.total_wrong,
            "correct": self.total_correct,
            "wrong_bins": self.total_wrong,
            "accuracy": accuracy,
            "avg_time": avg_drop_time,
            "rounds_completed": self.round_number,
            "mode": "hand_tracking_advanced"
        }
        
        self._speak(f"Great job! You sorted {self.total_correct} cards correctly!")
        print(f"\n[Session End] Duration={duration}s | Accuracy={accuracy}% | Avg drop time={avg_drop_time}s")
        
        return metrics

    def run(self) -> dict:
        """Main game loop."""
        print(f"[GrabSort Advanced] Starting session for child: {self.child_id}")
        self._start_round()
        
        round_complete_timer = 0
        
        while True:
            # Capture frame
            success, frame = self.camera.read()
            if not success:
                print("[GrabSort] Camera error")
                break
            
            frame = cv2.flip(frame, 1)
            
            # Hand detection
            hands, frame = self.detector.findHands(frame, flipType=False)
            
            pinching = False
            cursor = None
            
            if hands:
                hand = hands[0]
                lmList = hand['lmList']
                
                # Get index finger tip
                index_tip = lmList[8][:2]
                cursor = [index_tip[0], index_tip[1]]
                
                # Check pinch
                length, _, _ = self.detector.findDistance(lmList[8], lmList[12], frame, draw=False)
                if length < self.PINCH_THRESHOLD:
                    pinching = True
                
                # Update cards
                for card in self.cards:
                    card.update(cursor)
                
                self._draw_pinch_indicator(frame, cursor, pinching)
            
            # Check drops
            if not round_complete_timer:
                self._check_drops()
            
            # Draw trays
            for tray in self.trays:
                hovered = cursor is not None and tray.contains(cursor)
                tray.draw(frame, highlight=hovered)
            
            # Draw cards
            card_layer = np.zeros_like(frame, dtype=np.uint8)
            for card in self.cards:
                card.draw(card_layer)
            mask = card_layer.astype(bool)
            frame[mask] = cv2.addWeighted(frame, 0.45, card_layer, 0.55, 0)[mask]
            
            # Draw HUD
            self._draw_hud(frame)
            
            # Check round complete
            all_sorted = all(c.sorted for c in self.cards)
            if all_sorted and not round_complete_timer:
                round_complete_timer = 90
                self._speak("Amazing! All sorted!")
            
            if round_complete_timer > 0:
                self._draw_round_complete(frame)
                round_complete_timer -= 1
                if round_complete_timer == 0:
                    if self.round_number >= self.ROUNDS_PER_SESSION:
                        metrics = self._end_session()
                        self.camera.release()
                        cv2.destroyAllWindows()
                        return metrics
                    else:
                        self._start_round()
            
            # Display
            cv2.imshow("Grab & Sort — Advanced Hand Tracking", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                metrics = self._end_session()
                self.camera.release()
                cv2.destroyAllWindows()
                return metrics


def run(child_id: str = "") -> dict:
    """Entry point for advanced Grab & Sort module.
    
    Args:
        child_id: Unique identifier for the child
        
    Returns:
        Metrics dictionary with game statistics
    """
    game = GrabSortAdvanced(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Grab & Sort Advanced Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
