import os, subprocess, tempfile, uuid
from pathlib import Path
from flask import Flask, request, render_template, send_from_directory, flash, redirect, url_for
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
UPLOADS = BASE / "uploads"
OUTPUTS = BASE / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-for-production")
app.config["MAX_CONTENT_LENGTH"] = 300 * 1024 * 1024  # 300 MB upload cap
ALLOWED = {".mp4", ".mov", ".mkv", ".webm"}

def ffmpeg_path():
    return os.environ.get("FFMPEG_PATH", "ffmpeg")

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/enhance")
def enhance():
    f = request.files.get("video")
    if not f or not f.filename:
        flash("Please choose a video first.")
        return redirect(url_for("index"))

    ext = Path(secure_filename(f.filename)).suffix.lower()
    if ext not in ALLOWED:
        flash("Supported formats: MP4, MOV, MKV and WEBM.")
        return redirect(url_for("index"))

    quality = request.form.get("quality", "1080")
    if quality not in {"720", "1080", "2160"}:
        quality = "1080"

    job = uuid.uuid4().hex
    src = UPLOADS / f"{job}{ext}"
    out_name = f"nisar-enhanced-{job}.mp4"
    out = OUTPUTS / out_name
    f.save(src)

    # Verify duration before processing: this starter limits clips to 60 seconds.
    probe = subprocess.run(
        [ffmpeg_path(), "-i", str(src), "-f", "null", "-"],
        capture_output=True, text=True
    )
    import re
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", probe.stderr)
    if not match:
        src.unlink(missing_ok=True)
        flash("Could not read this video's duration. Try a standard MP4 file.")
        return redirect(url_for("index"))
    duration = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))
    if duration > 60:
        src.unlink(missing_ok=True)
        flash("This free starter version accepts videos up to 1 minute.")
        return redirect(url_for("index"))

    height = int(quality)
    # FFmpeg enhancement filters: scaling, mild denoise and sharpening.
    # These are conventional filters, not a trained AI restoration model.
    vf = f"hqdn3d=1.5:1.5:6:6,scale=-2:{height}:flags=lanczos,unsharp=5:5:0.8:3:3:0.3"
    cmd = [
        ffmpeg_path(), "-y", "-i", str(src), "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    src.unlink(missing_ok=True)
    if result.returncode != 0 or not out.exists():
        flash("Processing failed. Check that FFmpeg is installed and the video is supported.")
        return redirect(url_for("index"))
    return render_template("done.html", filename=out_name)

@app.get("/download/<path:filename>")
def download(filename):
    return send_from_directory(OUTPUTS, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
