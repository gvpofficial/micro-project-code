from __future__ import annotations

import math
import os
import random
import time
import urllib.request
from typing import List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options as base_options_module

# ---------------------------------------------------------------------------
# Settings — tweak these to change difficulty
# ---------------------------------------------------------------------------
WINDOW_NAME = "Balloon Pop"
CAMERA_INDEX = 0
FRAME_WIDTH = 960
FRAME_HEIGHT = 720

START_LIVES = 5
BALLOON_SPAWN_EVERY = 1.2  # seconds between new balloons
BALLOON_SPEED_MIN = 3
BALLOON_SPEED_MAX = 7
BALLOON_RADIUS_MIN = 35
BALLOON_RADIUS_MAX = 55
HIT_PADDING = 12  # extra pop radius beyond the balloon edge (pixels)
FINGER_TIP_ID = 8  # MediaPipe landmark index for the index fingertip

MODEL_FILE = "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

BALLOON_COLORS = [
    (80, 80, 255),  # red-ish (BGR)
    (80, 200, 80),  # green
    (255, 160, 60),  # blue
    (0, 200, 255),  # yellow
    (220, 100, 220),  # pink
    (0, 165, 255),  # orange
]


# ---------------------------------------------------------------------------
# Balloon — one falling circle the player tries to pop
# ---------------------------------------------------------------------------
class Balloon:
    def __init__(self, frame_w: int, frame_h: int):
        self.radius = random.randint(BALLOON_RADIUS_MIN, BALLOON_RADIUS_MAX)
        self.x = random.randint(self.radius, frame_w - self.radius)
        self.y = -self.radius
        self.speed = random.uniform(BALLOON_SPEED_MIN, BALLOON_SPEED_MAX)
        self.color = random.choice(BALLOON_COLORS)
        self.wobble = random.uniform(0.02, 0.05)
        self.phase = random.uniform(0, math.pi * 2)
        self.popped = False
        self.pop_frames = 0  # short burst animation after a pop

    def update(self) -> None:
        if self.popped:
            self.pop_frames += 1
            return
        self.y += self.speed
        # gentle side-to-side sway
        self.x += math.sin(self.y * self.wobble + self.phase) * 1.5

    def draw(self, frame: np.ndarray) -> None:
        if self.popped:
            # Expanding ring for a simple "pop" effect
            r = self.radius + self.pop_frames * 4
            alpha = max(0, 1.0 - self.pop_frames / 8)
            color = tuple(int(c * alpha) for c in self.color)
            cv2.circle(frame, (int(self.x), int(self.y)), r, color, 2)
            return

        center = (int(self.x), int(self.y))
        cv2.circle(frame, center, self.radius, self.color, -1)
        # highlight so balloons look round, not flat
        hx = int(self.x - self.radius * 0.3)
        hy = int(self.y - self.radius * 0.3)
        cv2.circle(frame, (hx, hy), max(4, self.radius // 5), (255, 255, 255), -1)
        # string
        cv2.line(
            frame,
            (int(self.x), int(self.y) + self.radius),
            (int(self.x), int(self.y) + self.radius + 25),
            (90, 90, 90),
            2,
        )

    def is_gone(self, frame_h: int) -> bool:
        if self.popped:
            return self.pop_frames > 8
        return self.y - self.radius > frame_h


# ---------------------------------------------------------------------------
# Game — score, lives, spawning, and drawing the HUD
# ---------------------------------------------------------------------------
class Game:
    def __init__(self, frame_w: int, frame_h: int):
        self.frame_w = frame_w
        self.frame_h = frame_h
        self.reset()

    def reset(self) -> None:
        self.balloons: List[Balloon] = []
        self.score = 0
        self.lives = START_LIVES
        self.last_spawn = time.time()
        self.game_over = False

    def update(self, fingertip: Optional[Tuple[int, int]]) -> None:
        if self.game_over:
            return

        now = time.time()
        if now - self.last_spawn >= BALLOON_SPAWN_EVERY:
            self.balloons.append(Balloon(self.frame_w, self.frame_h))
            self.last_spawn = now

        for balloon in self.balloons:
            balloon.update()
            if balloon.popped:
                continue
            if fingertip is not None:
                dist = math.hypot(balloon.x - fingertip[0], balloon.y - fingertip[1])
                if dist <= balloon.radius + HIT_PADDING:
                    balloon.popped = True
                    self.score += 1

        surviving: List[Balloon] = []
        for balloon in self.balloons:
            if balloon.is_gone(self.frame_h):
                # Missed — balloon fell off the bottom without being popped
                if not balloon.popped:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
            else:
                surviving.append(balloon)
        self.balloons = surviving

    def draw(self, frame: np.ndarray, fingertip: Optional[Tuple[int, int]]) -> None:
        for balloon in self.balloons:
            balloon.draw(frame)

        if fingertip is not None:
            cv2.circle(frame, fingertip, 12, (255, 255, 255), 2)
            cv2.circle(frame, fingertip, 5, (0, 255, 255), -1)

        # Semi-transparent top bar for score / lives
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.frame_w, 60), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

        cv2.putText(
            frame,
            f"Score: {self.score}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"Lives: {self.lives}",
            (self.frame_w - 180, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (180, 180, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Point with your index finger to pop balloons  |  Q quit",
            (20, self.frame_h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (230, 230, 230),
            1,
            cv2.LINE_AA,
        )

        if self.game_over:
            self._draw_game_over(frame)

    def _draw_game_over(self, frame: np.ndarray) -> None:
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.frame_w, self.frame_h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

        messages = [
            "GAME OVER",
            f"Final score: {self.score}",
            "Press R to play again, or Q to quit",
        ]
        y = self.frame_h // 2 - 40
        for i, text in enumerate(messages):
            scale = 1.4 if i == 0 else 0.8
            thickness = 3 if i == 0 else 2
            size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)[0]
            x = (self.frame_w - size[0]) // 2
            cv2.putText(
                frame,
                text,
                (x, y + i * 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                scale,
                (255, 255, 255),
                thickness,
                cv2.LINE_AA,
            )


# ---------------------------------------------------------------------------
# MediaPipe helpers
# ---------------------------------------------------------------------------
def ensure_model(path: str = MODEL_FILE) -> str:
    """Download the Hand Landmarker model the first time you run the game."""
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        return path
    print(f"Downloading hand model to {path} (one-time)...")
    urllib.request.urlretrieve(MODEL_URL, path)
    print("Download complete.")
    return path


def create_hand_landmarker(model_path: str) -> vision.HandLandmarker:
    options = vision.HandLandmarkerOptions(
        base_options=base_options_module.BaseOptions(model_asset_path=model_path),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    return vision.HandLandmarker.create_from_options(options)


def fingertip_from_landmarks(
    landmarks, frame_w: int, frame_h: int
) -> Tuple[int, int]:
    """Convert MediaPipe's normalized landmark into pixel coordinates."""
    tip = landmarks[FINGER_TIP_ID]
    return int(tip.x * frame_w), int(tip.y * frame_h)


def draw_hand(frame: np.ndarray, landmarks, frame_w: int, frame_h: int) -> None:
    """Draw a simple hand skeleton so you can see what MediaPipe detects."""
    points = [
        (int(lm.x * frame_w), int(lm.y * frame_h)) for lm in landmarks
    ]
    for connection in vision.HandLandmarksConnections.HAND_CONNECTIONS:
        start = points[connection.start]
        end = points[connection.end]
        cv2.line(frame, start, end, (80, 200, 120), 2)
    for point in points:
        cv2.circle(frame, point, 3, (0, 255, 255), -1)


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def main() -> None:
    model_path = ensure_model(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), MODEL_FILE)
    )
    landmarker = create_hand_landmarker(model_path)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        landmarker.close()
        raise RuntimeError(
            "Could not open webcam. Check CAMERA_INDEX or that no other app is using it."
        )

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    # Use the camera's actual size (it may ignore our requested values)
    ok, probe = cap.read()
    if not ok:
        landmarker.close()
        cap.release()
        raise RuntimeError("Webcam opened but no frames were received.")
    frame_h, frame_w = probe.shape[:2]

    game = Game(frame_w, frame_h)
    frame_timestamp_ms = 0

    print("Balloon Pop is running. Show your hand to the camera and point to pop!")
    print("Press Q to quit.")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Lost camera frame — exiting.")
                break

            # Mirror so moving your hand left moves the cursor left on screen
            frame = cv2.flip(frame, 1)

            # MediaPipe Image expects RGB; OpenCV gives BGR
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            # VIDEO mode needs a steadily increasing timestamp (milliseconds)
            frame_timestamp_ms += 33
            result = landmarker.detect_for_video(mp_image, frame_timestamp_ms)

            fingertip = None
            if result.hand_landmarks:
                landmarks = result.hand_landmarks[0]
                fingertip = fingertip_from_landmarks(landmarks, frame_w, frame_h)
                draw_hand(frame, landmarks, frame_w, frame_h)

            game.update(fingertip)
            game.draw(frame, fingertip)

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), ord("Q"), 27):  # Q or Esc
                break
            if game.game_over and key in (ord("r"), ord("R")):
                game.reset()
    finally:
        landmarker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()