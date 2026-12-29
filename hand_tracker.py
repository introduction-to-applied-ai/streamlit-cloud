# Standard library, OpenCV/NumPy image utilities, and MediaPipe Tasks API
from pathlib import Path
import threading
import urllib.request
import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Official pretrained MediaPipe HandLandmarker model file (float16)
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

# Landmark index pairs (0-20) defining the skeleton lines for thumb,
# four fingers, and the palm base
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]


# Ensure the model directory exists and download the .task file once if missing
def ensure_model(model_path: Path) -> Path:
    model_path.parent.mkdir(parents=True, exist_ok=True)
    if not model_path.exists():
        urllib.request.urlretrieve(MODEL_URL, model_path)
    return model_path


# Build a MediaPipe HandLandmarker configured for per-frame IMAGE inference
def load_hand_landmarker(model_path: str | Path, num_hands: int = 2):
    resolved = ensure_model(Path(model_path))
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(resolved)),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=num_hands,
        min_hand_detection_confidence=0.5,
    )
    return vision.HandLandmarker.create_from_options(options)


# Run hand landmark detection on a BGR frame and return an annotated copy
def track_hands(
    bgr: np.ndarray,
    detector,
    mirror: bool = True,
    show_labels: bool = True,
    lock: threading.Lock | None = None,
) -> np.ndarray:
    # Flip horizontally for selfie view (or copy to avoid mutating the input),
    # then convert BGR to RGB for MediaPipe
    frame = cv2.flip(bgr, 1) if mirror else bgr.copy()
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    # Run detection, optionally holding a lock when the detector is shared
    # across background threads
    if lock is not None:
        with lock:
            result = detector.detect(mp_image)
    else:
        result = detector.detect(mp_image)

    # Project normalized [0, 1] landmarks to pixel coordinates and draw the
    # hand skeleton (lines) and joint markers (circles)
    h, w, _ = frame.shape
    for idx, landmarks in enumerate(result.hand_landmarks):
        pts = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
        for start, end in HAND_CONNECTIONS:
            cv2.line(frame, pts[start], pts[end], (191, 212, 45), 2)
        for x, y in pts:
            cv2.circle(frame, (x, y), 4, (60, 146, 251), -1)

        # Optionally draw the Left/Right label near the wrist, clamped within
        # the frame bounds so the text never clips off-screen
        if show_labels and idx < len(result.handedness):
            label = result.handedness[idx][0].category_name
            x0, y0 = pts[0]
            cv2.putText(
                frame,
                label,
                (max(x0 - 20, 8), max(y0 - 12, 24)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

    return frame