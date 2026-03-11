"""
config.py – Central configuration for Blind Navigation Assistant.
Tune all parameters here without touching the main logic.
"""

# ==================================================
# MODEL SETTINGS
# ==================================================
MODEL_PATH = "yolov8s.pt"       # YOLOv8 model weights (yolov8n.pt = faster, yolov8s.pt = more accurate)
CONF_THRESHOLD = 0.25           # Minimum detection confidence (0.0 – 1.0)
IMG_SIZE = 1280                 # Inference image size (pixels)

# ==================================================
# CAMERA SETTINGS
# ==================================================
CAMERA_INDEX = 0                # Webcam index (0 = default, try 1/2 for external cameras)

# ==================================================
# FILE PATHS
# ==================================================
CAPTURE_DIR = "captures"        # Directory to save screenshot captures

# ==================================================
# VOICE SETTINGS
# ==================================================
COOLDOWN = 5.0                  # Seconds before re-announcing the same object
CLEAR_PATH_INTERVAL = 3.0       # Seconds between "path is clear" announcements
SPEECH_RATE = 180               # Words per minute for TTS
PREFERRED_VOICES = ["David", "Zira"]  # Preferred Windows TTS voices (in priority order)

# ==================================================
# DISTANCE ESTIMATION
# ==================================================
# Approximate real-world heights (meters) used for focal-length distance estimation
KNOWN_HEIGHTS = {
    "person": 1.7,
    "cell phone": 0.15,
    "bottle": 0.25,
    "laptop": 0.35,
    "cup": 0.12,
    "book": 0.25,
    "chair": 1.0,
    "dog": 0.6,
    "cat": 0.3,
    "car": 1.5,
    "bus": 3.0,
    "truck": 3.0,
    "bicycle": 1.2,
    "motorbike": 1.2,
    "traffic light": 2.5,
    "fire hydrant": 0.6,
    "stop sign": 0.9,
    "backpack": 0.5,
    "umbrella": 1.0,
    "handbag": 0.3,
    "suitcase": 0.7,
    "bench": 0.45,
    "keyboard": 0.05,
    "mouse": 0.04,
    "tv": 0.6,
    "microwave": 0.35,
    "refrigerator": 1.8,
    "table": 0.75,
    "door": 2.1,
}
DEFAULT_HEIGHT = 0.25           # Fallback height for unknown objects (meters)
FOCAL_LENGTH = 500.0            # Camera focal length (pixels) — calibrate for accuracy

# ==================================================
# DANGER THRESHOLDS (centimeters)
# ==================================================
DANGER_DIST_CM = 80             # < this → "very close" warning
NEAR_DIST_CM = 200              # < this → "ahead X centimeters"
                                # >= NEAR_DIST_CM → "far ahead"

# ==================================================
# HUD / DISPLAY SETTINGS
# ==================================================
MAX_ANNOUNCED_OBJECTS = 3       # Max number of closest objects to announce per cycle
DISPLAY_WINDOW_NAME = "Blind Navigation Assistant – YOLOv8"

# ==================================================
# DIRECTION ZONES (fraction of frame width)
# ==================================================
LEFT_BOUNDARY = 0.33            # x_center < LEFT_BOUNDARY  → "left"
RIGHT_BOUNDARY = 0.66           # x_center > RIGHT_BOUNDARY → "right"
                                # otherwise                  → "center"
