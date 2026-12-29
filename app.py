# Standard library, WebRTC video handling (PyAV + streamlit-webrtc),
# Streamlit UI, and local hand-tracking helpers
import os
from pathlib import Path
import tempfile
import threading
import av
import streamlit as st
from streamlit_webrtc import webrtc_streamer
from hand_tracker import load_hand_landmarker, track_hands

# Configure Streamlit page metadata and header text
st.set_page_config(page_title="Live Hand Tracker", layout="wide")
st.title("Real-Time Browser Hand Tracking")
st.caption("MediaPipe HandLandmarker + OpenCV streamed over WebRTC")

# Writable temporary path where the MediaPipe model file is cached
MODEL_PATH = Path(tempfile.gettempdir()) / "hand_landmarker.task"


# Load the MediaPipe detector once across reruns and pair it with a lock
# so background WebRTC frame callbacks access it safely
@st.cache_resource
def get_detector():
    return load_hand_landmarker(MODEL_PATH, num_hands=2), threading.Lock()


detector, detector_lock = get_detector()

# Mutable config dict shared between the Streamlit UI and the background
# WebRTC worker thread so toggle changes apply immediately
cfg = st.session_state.setdefault("cfg", {"mirror": True, "show_labels": True})

# Sidebar toggles controlling video mirroring and Left/Right hand labels
with st.sidebar:
    st.header("Stream Controls")
    cfg["mirror"] = st.toggle("Mirror Video", value=cfg["mirror"])
    cfg["show_labels"] = st.toggle("Show Hand Labels", value=cfg["show_labels"])

# Use Cloudflare Realtime TURN automatically when credentials exist in
# Streamlit Secrets/env; otherwise fall back to Google's public STUN server
def _has_cloudflare_turn() -> bool:
    if os.getenv("CLOUDFLARE_TURN_KEY_ID") and os.getenv("CLOUDFLARE_TURN_KEY_API_TOKEN"):
        return True
    try:
        return bool(
            st.secrets.get("CLOUDFLARE_TURN_KEY_ID")
            and st.secrets.get("CLOUDFLARE_TURN_KEY_API_TOKEN")
        )
    except Exception:
        return False


rtc_config = (
    None
    if _has_cloudflare_turn()
    else {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
)


# Process each incoming webcam frame: convert to BGR, draw hand landmarks,
# and wrap the annotated image back into a PyAV VideoFrame
def video_frame_callback(frame: av.VideoFrame) -> av.VideoFrame:
    bgr = frame.to_ndarray(format="bgr24")
    annotated = track_hands(
        bgr,
        detector,
        mirror=cfg["mirror"],
        show_labels=cfg["show_labels"],
        lock=detector_lock,
    )
    return av.VideoFrame.from_ndarray(annotated, format="bgr24")


# Start the browser WebRTC video stream (640x480 video, audio disabled)
# and run frame processing asynchronously
webrtc_streamer(
    key="hand-tracker",
    video_frame_callback=video_frame_callback,
    media_stream_constraints={"video": {"width": 640, "height": 480}, "audio": False},
    rtc_configuration=rtc_config,
    async_processing=True,
)