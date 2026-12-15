# 🔍 Stream Text Blur

A prototype **Twitch extension** that hides sensitive text in a streamer's screen, such as emails, IP addresses, home addresses, 2FA codes or private notifications.
Each frame goes through **Tesseract OCR** to find the words, and **OpenCV** blurs every word it reads with enough confidence.

[![Try it in your browser](https://img.shields.io/badge/▶%20Try%20it-GitHub%20Pages-2ea44f)](https://ghostland-dev.github.io/stream-text-blur/)
[![Live demo](https://img.shields.io/badge/🤗%20Live%20demo-Hugging%20Face-yellow)](https://huggingface.co/spaces/__HF_USER__/stream-text-blur)
[![Showcase](https://img.shields.io/badge/All%20projects-GitHub%20Pages-blue)](https://ghostland-dev.github.io/opencv-projects/)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![License](https://img.shields.io/badge/license-MIT-green)

| Before | After |
|---|---|
| ![Before](docs/before.jpg) | ![After](docs/after.jpg) |

*The sample frame is synthetic: the email, IP, address and bank code are made up.*

---

## Try it

**In your browser:** [ghostland-dev.github.io/stream-text-blur](https://ghostland-dev.github.io/stream-text-blur/) runs the same OCR + blur with Tesseract.js and the canvas. Nothing is uploaded.

**Online:** open the [live demo](https://huggingface.co/spaces/__HF_USER__/stream-text-blur), upload a screenshot (or [`samples/stream_frame.png`](samples/stream_frame.png)), and click **Blur text**.
- **OCR confidence**: only words read with at least this confidence (0–100) are blurred. Lower it to catch more text.
- **Blur strength**: the size of the Gaussian kernel.

**Locally with Docker:**

```bash
git clone https://github.com/ghostland-dev/stream-text-blur.git
cd stream-text-blur
docker build -t stream-text-blur .
docker run -p 7860:7860 stream-text-blur      # http://localhost:7860
```

**Locally with Python.** Install Tesseract first (`sudo apt install tesseract-ocr`, `brew install tesseract`, or the [Windows installer](https://github.com/UB-Mannheim/tesseract/wiki)):

```bash
pip install -r requirements.txt
python app.py                                          # web demo on http://localhost:5000
python ai_model/main.py samples/stream_frame.png -o out.jpg --min-conf 60   # command line
```

## How it works

1. The frame is converted to grayscale (`cv2.cvtColor`).
2. `pytesseract.image_to_data` returns every word with its bounding box and a confidence score.
3. Each word above the threshold gets a small padding, then that region is replaced with a strong Gaussian blur (`cv2.GaussianBlur`).

All the logic is in `blur_text()` in [`ai_model/main.py`](ai_model/main.py), so the web demo, the CLI and the Node backend share the same code.

## Project structure

```
ai_model/main.py      OCR + blur (Python function and CLI)
app.py, templates/    Flask web demo used by the live Space
backend/index.js      Express API for the Twitch extension (POST /detect-blur runs the Python script)
frontend/App.jsx      React panel for the extension ("Blur Background" button)
samples/              Synthetic test frame
Dockerfile            Image used by the Hugging Face Space
```

## API (web demo)

| Method | Endpoint | Body | Response |
|---|---|---|---|
| `POST` | `/api/blur` | `multipart/form-data`: `image`, `min_conf` (default 60), `kernel` (odd, default 99) | `{ "regions": 45, "words": [...], "image": "<base64 jpeg>" }` |
| `GET` | `/api/health` | – | `{ "status": "ok" }` |

## Roadmap

- Capture frames live from OBS instead of single screenshots.
- Only blur patterns that look sensitive (emails, IPs, phone numbers, codes) instead of all text.
- Package the React panel as a real Twitch Extension.

## Tech stack

Python · OpenCV · Tesseract OCR (pytesseract) · Flask · Node.js / Express · React · Docker

## License

[MIT](LICENSE)

---

Made by **Ismail Mouyahada** · [GitHub](https://github.com/ghostland-dev)
