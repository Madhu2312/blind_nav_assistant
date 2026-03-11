"""
utils.py – Helper utilities for Blind Navigation Assistant.
Handles HUD drawing, danger zone overlays, and capture management.
"""

import cv2
import os
import json
import time
import threading
import pyttsx3
from config import (
    CAPTURE_DIR, SPEECH_RATE, PREFERRED_VOICES,
    DANGER_DIST_CM, LEFT_BOUNDARY, RIGHT_BOUNDARY
)


# ==================================================
# TEXT-TO-SPEECH
# ==================================================
def speak(text: str) -> None:
    """Speak text offline using pyttsx3 (blocks until done)."""
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        for v in voices:
            if any(name in v.name for name in PREFERRED_VOICES):
                engine.setProperty("voice", v.id)
                break
        engine.setProperty("rate", SPEECH_RATE)
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception:
        pass  # silently ignore pyttsx3 warnings / driver errors


def speak_async(text: str) -> None:
    """Run speech on a background daemon thread so video feed is not blocked."""
    threading.Thread(target=speak, args=(text,), daemon=True).start()


# ==================================================
# DISTANCE & DIRECTION
# ==================================================
def estimate_distance(known_heights: dict, label: str, box_h: int,
                      focal_length: float, default_height: float) -> float | None:
    """Return estimated distance in metres using the pinhole camera model."""
    if box_h <= 0:
        return None
    real_h = known_heights.get(label, default_height)
    return (real_h * focal_length) / box_h


def get_direction(x_center: int, frame_width: int) -> str:
    """Return 'left', 'center', or 'right' based on object x position."""
    if x_center < frame_width * LEFT_BOUNDARY:
        return "left"
    elif x_center > frame_width * RIGHT_BOUNDARY:
        return "right"
    return "center"


# ==================================================
# DRAWING HELPERS
# ==================================================
def draw_hud(frame, fps: float, num_objects: int, paused: bool, total_detected: int) -> None:
    """
    Overlay a semi-transparent HUD in the top-left corner of *frame*.

    Shows: FPS · objects in view · pause state · lifetime detection count.
    """
    h, w = frame.shape[:2]

    # HUD background panel
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (280, 110), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

    # Text lines
    status = "[ PAUSED ]" if paused else "[ RUNNING ]"
    status_color = (0, 120, 255) if paused else (0, 230, 80)

    lines = [
        (f"FPS: {fps:.1f}",              (200, 200, 200)),
        (f"Objects in view: {num_objects}", (200, 200, 200)),
        (f"Total detected : {total_detected}", (200, 200, 200)),
        (status,                          status_color),
    ]
    for i, (text, color) in enumerate(lines):
        cv2.putText(frame, text, (10, 22 + i * 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1, cv2.LINE_AA)

    # Controls hint bar at bottom
    hint = "  Q: Quit    P: Pause/Resume    C: Capture"
    cv2.rectangle(frame, (0, h - 28), (w, h), (20, 20, 20), -1)
    cv2.putText(frame, hint, (8, h - 9),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (160, 160, 160), 1, cv2.LINE_AA)


def draw_bounding_boxes(frame, detections: list) -> None:
    """
    Draw bounding boxes + label text on *frame*.

    Args:
        detections: list of (label, dist_cm, direction, (x1,y1,x2,y2))
    """
    for label, dist_cm, direction, (x1, y1, x2, y2) in detections:
        # Green = safe distance, Red = danger
        color = (0, 200, 80) if dist_cm > DANGER_DIST_CM else (0, 60, 255)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        badge = f"{label}  {dist_cm}cm  {direction}"
        (tw, th), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
        by = max(y1 - 6, th + 4)
        cv2.rectangle(frame, (x1, by - th - 4), (x1 + tw + 6, by + 2), color, -1)
        cv2.putText(frame, badge, (x1 + 3, by - 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)


def draw_danger_overlay(frame, detections: list) -> None:
    """
    Render a red translucent danger zone strip at the bottom of *frame*
    when any detection is within DANGER_DIST_CM.
    """
    if any(d[1] <= DANGER_DIST_CM for d in detections):
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h - 60), (w, h - 28), (0, 0, 200), -1)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        cv2.putText(frame, "⚠  DANGER – OBSTACLE VERY CLOSE",
                    (w // 2 - 180, h - 37),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)


# ==================================================
# CAPTURE MANAGEMENT
# ==================================================
def save_capture(frame, detections: list, capture_dir: str = CAPTURE_DIR) -> str:
    """
    Save *frame* as JPEG and write a JSON sidecar with detection metadata.

    Returns the saved image path.
    """
    os.makedirs(capture_dir, exist_ok=True)
    ts = int(time.time())
    img_path = os.path.join(capture_dir, f"capture_{ts}.jpg")
    meta_path = os.path.join(capture_dir, f"capture_{ts}.json")

    cv2.imwrite(img_path, frame)

    meta = {
        "timestamp": ts,
        "image": img_path,
        "detections": [
            {"label": lbl, "dist_cm": d, "direction": dr}
            for lbl, d, dr, _ in detections
        ],
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    return img_path
