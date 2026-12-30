# Live Hand Tracker

A real-time hand-tracking web app that runs directly in your browser. It captures video from your webcam, detects up to two hands using **MediaPipe HandLandmarker**, draws the 21 hand landmarks and skeleton with **OpenCV**, and streams the annotated video back to you via **Streamlit** and **WebRTC**.

---

## Features

- **Real-time browser webcam tracking** — no desktop GUI window required.
- **Multi-hand detection** — tracks up to 2 hands at once with 21 keypoints per hand.
- **Live sidebar controls** — toggle **Mirror Video** (selfie view) and **Show Hand Labels** (`Left` / `Right`) while the stream is running.
- **Automatic model download** — downloads the official MediaPipe `hand_landmarker.task` model once on first launch and caches it in your system's temp folder.
- **Cloud-ready** — configured for one-click deployment on Streamlit Community Cloud, with automatic Cloudflare TURN support (and public STUN fallback).

---

## Project Structure

| File | Purpose |
| --- | --- |
| `app.py` | Main Streamlit application, sidebar controls, and WebRTC video stream setup. |
| `hand_tracker.py` | Downloads the MediaPipe model, runs hand detection, and draws the skeleton and labels on each frame. |
| `test_hand_tracker.py` | Fast, offline unit tests using a mock detector (no webcam or model download needed). |
| `requirements.txt` | Python packages needed to run the app in production. |
| `requirements-dev.txt` | Includes `requirements.txt` plus `pytest` for local testing. |
| `packages.txt` | Linux system libraries (`libgl1`, `libegl1`, `libgles2`, `libglib2.0-0`) required by OpenCV and MediaPipe on Streamlit Cloud. |

---

## How It Works

1. Your browser captures webcam video (`640x480`, audio off) and sends frames to the app using `streamlit-webrtc`.
2. `app.py` converts each incoming frame to an OpenCV image and passes it to `track_hands()` in `hand_tracker.py`.
3. MediaPipe's `HandLandmarker` finds hand landmarks and handedness (`Left`/`Right`), and OpenCV draws the skeleton lines, joint circles, and optional text labels.
4. The annotated frame is sent back to your browser in real time.

---

## Prerequisites

- **Python 3.12** (recommended for smooth prebuilt package installation)
- A **webcam** and a modern browser (Chrome, Edge, Firefox, or Safari)
- **Git** (if cloning from GitHub)

---

## Run Locally

### 1. Open the project folder

```bash
git clone <your-repo-url>
cd streamlit-cloud
```

*(If you already have the folder on your computer, just open a terminal inside it.)*

### 2. Create and activate a virtual environment

A virtual environment keeps this project's packages isolated from the rest of your system.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try activating again.

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements-dev.txt
```

### 4. Start the app

```bash
streamlit run app.py
```

Streamlit will open the app in your browser (usually at `http://localhost:8501`). Click **START**, allow webcam access when prompted, and hold your hands up to the camera.

> **Note:** On the very first run, the app downloads the MediaPipe `hand_landmarker.task` model (~8 MB), so startup may take a few extra seconds.

---

## Run Tests

To verify the hand-tracking logic locally without needing a webcam or internet connection:

```bash
pytest
```

The test suite in `test_hand_tracker.py` uses a lightweight mock detector to check that:
- `track_hands()` does not mutate the original input image.
- `mirror=True` flips frames horizontally as expected.

---

## Deploy to Streamlit Community Cloud

1. **Push this repository to GitHub.**
   Make sure `app.py`, `hand_tracker.py`, `requirements.txt`, and `packages.txt` are in the repository.
2. **Create a new app** at [share.streamlit.io](https://share.streamlit.io):
   - Select your GitHub repository and branch (usually `main`).
   - Set **Main file path** to `app.py`.
3. **Choose Python 3.12:**
   Open **Advanced settings** and select **Python 3.12** so `mediapipe`, `av`, and `opencv-python-headless` install cleanly from prebuilt wheels.
4. **Click Deploy.**
   Streamlit Cloud will automatically install the Python packages from `requirements.txt` and the Linux graphics libraries from `packages.txt`.

### Optional: Add Cloudflare Realtime TURN (Recommended for Cloud)

WebRTC video streams sometimes fail to connect on school, office, or mobile networks with strict firewalls. Adding a **TURN server** relays the video reliably through those networks.

- Without secrets configured, the app automatically falls back to Google's public STUN server (`stun:stun.l.google.com:19302`), which works on most home networks.
- To enable Cloudflare Realtime TURN, open **App Settings → Secrets** in Streamlit Cloud and add:

```toml
CLOUDFLARE_TURN_KEY_ID = "your-turn-key-id"
CLOUDFLARE_TURN_KEY_API_TOKEN = "your-turn-api-token"
```

---

## Troubleshooting

- **Browser says camera access denied:** Check the camera icon in your browser's address bar and allow webcam permission for the site, then refresh.
- **Video stays on "Connecting..." on Streamlit Cloud:** Your network is likely blocking direct WebRTC connections. Configure the Cloudflare Realtime TURN secrets described above.
- **`OSError` when loading MediaPipe on Streamlit Cloud:** Verify that `packages.txt` is at the root of your GitHub repo and contains `libgl1`, `libegl1`, `libgles2`, and `libglib2.0-0` (with Unix LF line endings). Then click **Manage app → Reboot app** so the container reinstalls system packages.
- **Slow first load:** The app downloads the MediaPipe model file once into the temporary directory; subsequent runs reuse the cached file.
