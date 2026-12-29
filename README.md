# Live Hand Tracker (Streamlit Community Cloud)

Real-time browser hand landmark tracking built with **MediaPipe HandLandmarker**, **OpenCV**, and **streamlit-webrtc**.

## Local Development

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements-dev.txt
pytest
streamlit run app.py
```

## Deploying to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a new app pointing to `app.py` on branch `main`.
3. Under **Advanced settings**, select **Python 3.12** for smooth prebuilt wheel installation (`mediapipe`, `av`, `opencv-python-headless`).
4. *(Recommended for WebRTC behind NAT/firewalls)* Add your **Cloudflare Realtime TURN** credentials as top-level keys in **App Settings → Secrets**:

```toml
CLOUDFLARE_TURN_KEY_ID = "your-turn-key-id"
CLOUDFLARE_TURN_KEY_API_TOKEN = "your-turn-api-token"
```

System libraries (`libgl1`, `libglib2.0-0`) are installed automatically via `packages.txt`.
