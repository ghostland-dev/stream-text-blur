"""Web demo: upload a stream frame, get it back with the text blurred."""
import base64
import os
import sys

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "ai_model"))
from main import blur_text  # noqa: E402

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def to_b64(image):
    ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return base64.b64encode(buf).decode()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/blur")
def blur():
    file = request.files.get("image")
    if file is None:
        return jsonify(error="No image provided"), 400
    image = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return jsonify(error="Could not read the image"), 400
    min_conf = float(request.form.get("min_conf", 60))
    kernel = int(request.form.get("kernel", 99))
    blurred, boxes = blur_text(image, min_conf=min_conf, kernel=kernel)
    return jsonify(regions=len(boxes), words=[b["text"] for b in boxes], image=to_b64(blurred))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
