# ============================================================
#   AUTONOMOUS HUMAN VIOLENCE DETECTION IN SMART SURVEILLANCE
#   CONFIGURATION FILE — v2.0
#   Updated API: Roboflow run_workflow + general-segmentation
# ============================================================

import os

try:
    import torch
except Exception:  # pragma: no cover - optional dependency
    torch = None

# --- ROBOFLOW API SETTINGS (NEW API) ---
API_KEY          = os.getenv("ROBOFLOW_API_KEY", "p5Fr0gMJJSPWAcmJFO3L")
API_URL          = "https://serverless.roboflow.com"
WORKSPACE        = "loki-ellz7"
WORKFLOW_ID      = "general-segmentation-api-2"
IMAGE_INPUT      = "image"
USE_CACHE        = True                  # Cache workflow definition for 15 minutes

# --- ULTRALYTICS TRAINING SETTINGS ---
ULTRALYTICS_API_KEY = os.getenv("ULTRALYTICS_API_KEY", "ul_017af9cae050084c1917e8bfae2efeaf7f6a514e")

# --- LOCAL GPU INFERENCE SETTINGS ---
USE_LOCAL_GPU_MODEL = os.getenv("USE_LOCAL_GPU_MODEL", "true").lower() in {"1", "true", "yes", "on"}
LOCAL_MODEL_PATH = os.getenv("LOCAL_MODEL_PATH", "best.pt")
LOCAL_IMGSZ = int(os.getenv("LOCAL_IMGSZ", "640"))
LOCAL_CONFIDENCE_THRESHOLD = float(os.getenv("LOCAL_CONFIDENCE_THRESHOLD", "0.25"))
LOCAL_IOU_THRESHOLD = float(os.getenv("LOCAL_IOU_THRESHOLD", "0.45"))
LOCAL_MAX_DETECTIONS = int(os.getenv("LOCAL_MAX_DETECTIONS", "50"))


def resolve_inference_backend(prefer_local=True, model_path=None):
    """Return the preferred backend: local_yolo or roboflow."""
    candidate = model_path or LOCAL_MODEL_PATH
    if prefer_local and USE_LOCAL_GPU_MODEL:
        if candidate and os.path.exists(candidate):
            return "local_yolo"
        if candidate and os.path.basename(candidate) in {"best.pt", "yolov8n.pt", "yolov8s.pt", "yolo11n.pt"}:
            return "local_yolo"
    return "roboflow"


def get_device():
    """Prefer CUDA for RTX 3050 and fall back to CPU if unavailable."""
    if torch is not None and torch.cuda.is_available():
        return "cuda"
    return "cpu"

# --- CLASS NAMES FROM YOUR ROBOFLOW MODEL ---
VIOLENCE_CLASSES     = ["violence", "Violence"]
NON_VIOLENCE_CLASSES = ["non_violence", "non-violence", "NonViolence", "normal"]
CLASSES_PARAM        = "non_violence, violence"   # Passed to run_workflow parameters

# --- WEBCAM SETTINGS ---
CAMERA_INDEX     = 0                     # 0 = default webcam, 1 = external camera
RESOLUTION_W     = 1280
RESOLUTION_H     = 720
FRAME_RATE       = 20                    # Target FPS for webcam capture

# --- ALERT SETTINGS ---
ALERT_SOUND_FILE    = "alert_sound.wav"  # Place this WAV file in the project folder
ALERT_COOLDOWN_SEC  = 5                  # Seconds between repeated alerts

# --- VIDEO SAVING SETTINGS ---
SAVE_VIDEO            = True             # Set False to disable saving
SAVE_ON_VIOLENCE_ONLY = True             # True = save only when violence detected
SAVED_VIDEOS_FOLDER   = "saved_videos"  # Folder to save recordings
VIDEO_FPS             = 20.0
VIDEO_CODEC           = "mp4v"           # mp4v / XVID

# --- EMAIL ALERT SETTINGS (Optional) ---
EMAIL_ALERTS_ENABLED  = False            # Set True to enable email alerts
SENDER_EMAIL          = "youremail@gmail.com"
SENDER_APP_PASSWORD   = "your_16digit_app_password"
RECEIVER_EMAIL        = "controlroom@gmail.com"
SMTP_SERVER           = "smtp.gmail.com"
SMTP_PORT             = 587

# --- DISPLAY SETTINGS ---
WINDOW_TITLE          = "Violence Detection - Control Monitor"
FONT_SCALE            = 0.75
BOX_THICKNESS         = 2

# --- MOTION DETECTION SETTINGS ---
MOTION_DETECTION_ENABLED = True
MOTION_BLUR_SIZE         = (21, 21)
MOTION_THRESHOLD         = 25
MOTION_MIN_AREA          = 1200

# --- STATUS COLORS (BGR format for OpenCV) ---
COLOR_SAFE            = (0, 255, 0)      # Green  → Normal / Safe
COLOR_VIOLENCE        = (0, 0, 255)      # Red    → Violence detected
COLOR_WARNING         = (0, 165, 255)    # Orange → Motion detected / Warning
COLOR_TEXT            = (255, 255, 255)  # White  → Labels

# --- DEBUG / TESTING ---
DEBUG_SAVE_MISSES        = True
DEBUG_SAVE_FOLDER        = "debug_misses"
# When confidence is below this and no violence is detected, save frame+response
CONFIDENCE_SAVE_THRESHOLD = 0.50
# Keys for runtime control (single-letter)
FORCE_INFER_KEY = "i"
TOGGLE_MOTION_KEY = "m"
