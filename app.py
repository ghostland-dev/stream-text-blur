"""Stream Text Blur: Flask server.

- `/` serves the web demo from site/ (same page as GitHub Pages; OCR runs in the browser).
- `/api/blur` runs the Python/OpenCV engine (ai_model/main.py) on an uploaded frame.
"""
import base64
import os
import sys

import cv2
import numpy as np
from flask import Flask, jsonify, request, send_from_directory

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_model"))
from main import blur_text  # noqa: E402

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def to_b64(image):
    ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return base64.b64encode(buf).decode()


@app.get("/")
def index():
    return send_from_directory(SITE, "index.html")


@app.get("/<path:path>")
def site_files(path):
    return send_from_directory(SITE, path)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/blur")
def blur():
    """Form fields: image (required), mode = smart | all, style = blur | pixelate | bar,
    min_conf (0-100, default 45), kernel (odd, default 99)."""
    file = request.files.get("image")
    if file is None:
        return jsonify(error="No image provided"), 400
    image = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return jsonify(error="Could not read the image"), 400
    try:
        min_conf = float(request.form.get("min_conf", 45))
        kernel = int(request.form.get("kernel", 99))
    except ValueError:
        return jsonify(error="min_conf and kernel must be numbers"), 400
    mode = request.form.get("mode", "smart")
    style = request.form.get("style", "blur")
    blurred, boxes = blur_text(image, min_conf=min_conf, kernel=kernel, mode=mode, style=style)
    return jsonify(
        regions=len(boxes),
        items=[{"category": b["category"], "text": b["text"], "box": b["box"]} for b in boxes],
        words=[b["text"] for b in boxes],
        image=to_b64(blurred),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
