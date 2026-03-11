"""
detect_with_distance.py – Main entry point for Blind Navigation Assistant.

Features:
  • Real-time object detection via YOLOv8 (Ultralytics)
  • Mono-camera distance estimation using known object heights
  • Left / center / right direction detection
  • Threaded TTS voice alerts (pyttsx3, fully offline)
  • Multi-object announcements (top-3 closest per cycle)
  • Proximity danger overlay when obstacles are very close
  • On-screen HUD (FPS, object count, pause state, controls)
  • Keyboard shortcuts: Q = quit, P = pause/resume, C = capture

Usage:
    python detect_with_distance.py

Requirements:
    pip install -r requirements.txt
"""

import cv2
import time
import os

from ultralytics import YOLO

from config import (
    MODEL_PATH, CAMERA_INDEX, CONF_THRESHOLD, IMG_SIZE,
    COOLDOWN, CLEAR_PATH_INTERVAL, CAPTURE_DIR,
    KNOWN_HEIGHTS, DEFAULT_HEIGHT, FOCAL_LENGTH,
    DANGER_DIST_CM, NEAR_DIST_CM, MAX_ANNOUNCED_OBJECTS,
    DISPLAY_WINDOW_NAME,
)
from utils import (
    speak_async, estimate_distance, get_direction,
    draw_hud, draw_bounding_boxes, draw_danger_overlay,
    save_capture,
)

os.makedirs(CAPTURE_DIR, exist_ok=True)


# ==================================================
# VOICE MESSAGE BUILDER
# ==================================================
def build_alert_message(label: str, dist_cm: int, direction: str) -> str:
    """Return a natural-language alert string based on proximity."""
    if dist_cm < DANGER_DIST_CM:
        return f"Warning! {label} very close on your {direction}."
    elif dist_cm < NEAR_DIST_CM:
        return f"{label} ahead, about {dist_cm} centimetres, on your {direction}."
    else:
        return f"{label} far ahead on your {direction}."


# ==================================================
# MAIN
# ==================================================
def main() -> None:
    model = YOLO(MODEL_PATH)
    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        print("[ERROR] Cannot open webcam – check CAMERA_INDEX in config.py")
        return

    speak_async("System ready. Starting blind navigation assistant.")

    # State
    last_spoken: dict[str, float] = {}
    last_clear_time: float = 0.0
    last_clear_said: bool = False
    paused: bool = False
    total_detected: int = 0

    # FPS tracking
    fps: float = 0.0
    fps_timer = time.time()
    fps_frame_count: int = 0

    print(f"[INFO] Model loaded: {MODEL_PATH}")
    print("[INFO] Controls – Q: quit  |  P: pause/resume  |  C: capture screenshot")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame – camera disconnected?")
            break

        # ── FPS ─────────────────────────────────────────────────────────────
        fps_frame_count += 1
        elapsed = time.time() - fps_timer
        if elapsed >= 1.0:
            fps = fps_frame_count / elapsed
            fps_frame_count = 0
            fps_timer = time.time()

        # ── SKIP DETECTION WHEN PAUSED ───────────────────────────────────────
        if paused:
            draw_hud(frame, fps, 0, paused=True, total_detected=total_detected)
            cv2.imshow(DISPLAY_WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("p"):
                paused = False
                speak_async("Resumed.")
            continue

        # ── INFERENCE ────────────────────────────────────────────────────────
        H, W = frame.shape[:2]
        results = model.predict(frame, imgsz=IMG_SIZE, conf=CONF_THRESHOLD, verbose=False)[0]

        detections = []
        for det in results.boxes:
            x1, y1, x2, y2 = map(int, det.xyxy[0].tolist())
            cls_id = int(det.cls[0])
            label = model.names.get(cls_id, str(cls_id))

            box_h = y2 - y1
            dist_m = estimate_distance(KNOWN_HEIGHTS, label, box_h, FOCAL_LENGTH, DEFAULT_HEIGHT)
            if dist_m is None:
                continue

            dist_cm = int(dist_m * 100)
            x_center = (x1 + x2) // 2
            direction = get_direction(x_center, W)
            detections.append((label, dist_cm, direction, (x1, y1, x2, y2)))

        # Sort closest-first
        detections.sort(key=lambda d: d[1])
        total_detected += len(detections)

        # ── DRAWING ──────────────────────────────────────────────────────────
        draw_bounding_boxes(frame, detections)
        draw_danger_overlay(frame, detections)
        draw_hud(frame, fps, len(detections), paused=False, total_detected=total_detected)

        # ── VOICE ANNOUNCEMENTS ──────────────────────────────────────────────
        now = time.time()

        if not detections:
            if now - last_clear_time > CLEAR_PATH_INTERVAL and not last_clear_said:
                speak_async("Path is clear ahead.")
                last_clear_time = now
                last_clear_said = True
        else:
            last_clear_said = False
            announced = 0
            for label, dist_cm, direction, _ in detections:
                if announced >= MAX_ANNOUNCED_OBJECTS:
                    break
                if now - last_spoken.get(label, 0) > COOLDOWN:
                    msg = build_alert_message(label, dist_cm, direction)
                    speak_async(msg)
                    last_spoken[label] = now
                    announced += 1

        # ── DISPLAY ──────────────────────────────────────────────────────────
        cv2.imshow(DISPLAY_WINDOW_NAME, frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            speak_async("Shutting down. Goodbye.")
            break
        elif key == ord("p"):
            paused = True
            speak_async("Paused.")
        elif key == ord("c"):
            path = save_capture(frame, detections)
            speak_async("Screenshot saved.")
            print(f"[INFO] Capture saved to {path}")

    # ── CLEANUP ──────────────────────────────────────────────────────────────
    cap.release()
    cv2.destroyAllWindows()
    print(f"[INFO] Session ended. Total objects detected: {total_detected}")


# ==================================================
# ENTRY POINT
# ==================================================
if __name__ == "__main__":
    main()