# Nisar Video Enhance AI — starter

A small Flask web app that can also be installed on Android as a PWA from a supported browser.

## Features
- Upload MP4, MOV, MKV or WEBM videos
- Enforces a 60-second clip limit
- Export at 720p, 1080p or 2160p (4K)
- FFmpeg denoising, sharpening and Lanczos upscaling
- No subscription, coins or credits in this code

## Important accuracy note
This is a functional starter, not a true AI video restoration engine. FFmpeg filters can improve appearance, but they cannot reliably reconstruct lost details or truly unblur footage like a trained neural model. A real AI pipeline needs compatible open-source model weights, their license review, and usually a GPU server or supported on-device runtime. Model weights are not bundled in this starter.

## Requirements
- Python 3.10+
- FFmpeg installed and available on PATH
- Enough disk space and CPU/GPU resources; 4K processing can be slow

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Android
Deploy this app to a secure HTTPS host, open it in Chrome on Android, then use the browser menu's **Install app** or **Add to Home screen** option. This creates an installable PWA; it is not a native APK.

## GitHub
Create a new GitHub repository, upload these files, and follow the run instructions above. Do not expose private server credentials. For public deployment, set a strong `SECRET_KEY`, configure upload limits and cleanup, add authentication/rate limits, and use a background job queue for long video processing.
