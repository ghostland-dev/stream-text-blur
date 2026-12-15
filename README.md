# Stream Text Blur

A prototype **Twitch extension** that hides sensitive text in a streamer's screen, such as emails, IP addresses, home addresses, 2FA codes or private notifications.
Each frame goes through **Tesseract OCR**, smart rules pick out what's private, and **OpenCV** hides it. It also runs **in your browser** with Tesseract.js.

[![Try it in your browser](https://img.shields.io/badge/Live%20demo-GitHub%20Pages-2ea44f?logo=githubpages&logoColor=white)](https://ghostland-dev.github.io/stream-text-blur/)
[![Showcase](https://img.shields.io/badge/All%20projects-GitHub%20Pages-blue)](https://ghostland-dev.github.io/opencv-projects/)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![License](https://img.shields.io/badge/license-MIT-green)
[![Author](https://img.shields.io/badge/Author-Ismail%20Mouyahada-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/ismail-mouyahada)

| Before | After |
|---|---|
| ![Before](docs/before.jpg) | ![After](docs/after.jpg) |

*The sample frame is synthetic: the email, IP, address and bank code are made up.*

---

## Try it

**In your browser:** [ghostland-dev.github.io/stream-text-blur](https://ghostland-dev.github.io/stream-text-blur/). Nothing is uploaded.

- Pick one of the 4 sample frames, drop or paste a screenshot, or **grab a frame from your screen**. Protection starts automatically.
- **Sensitive only** hides emails, IPs, phone numbers, one-time codes, IBANs, card numbers, addresses, invite links and passwords; **All text** hides every word.
- Choose the style (blur, pixelate, black bar or a redacted label) and drag across the image to compare before and after. Turn categories on or off in the side panel.
- **Leak hunt:** on the samples, find every leak in 30 seconds by clicking on it, then compare your score with the AI's.

**Locally with Docker** (same page plus the API):

```bash
git clone https://github.com/ghostland-dev/stream-text-blur.git
cd stream-text-blur
docker build -t stream-text-blur .
docker run -p 7860:7860 stream-text-blur      # http://localhost:7860
```

**Locally with Python.** Install Tesseract first (`sudo apt install tesseract-ocr`, `brew install tesseract`, or the [Windows installer](https://github.com/UB-Mannheim/tesseract/wiki)):

```bash
pip install -r requirements.txt
python app.py                                                   # web demo on http://localhost:5000
python ai_model/main.py site/samples/terminal.png -o out.jpg    # command line: sensitive text only
python ai_model/main.py frame.png -o out.jpg --all              # every word
```

## How it works

1. **Read.** The frame is converted to greyscale and upscaled ×2 when it's small, then Tesseract returns every word with its box and confidence. A second pass reads the negative of the brightest channel (HSV value), which catches light or coloured text on dark panels (chat overlays, terminals, links).
2. **Classify.** Words are grouped into lines and matched against rules ([`ai_model/sensitive.py`](ai_model/sensitive.py), mirrored in [`site/sensitive.js`](site/sensitive.js)): email, IP, phone, code (4–8 digits, but not ports like `:3000` or versions), IBAN, card number, address, date, MAC address, invite link, and the value after *password / PIN / token / API key*, even when it sits in another column.
3. **Hide.** Each sensitive word gets a small padding and is blurred twice with `cv2.GaussianBlur` (or pixelated, or covered with a black bar).

All four samples contain planted leaks; both the browser and the Python versions catch 24 out of 24.

## Project structure

```
ai_model/main.py         OCR (two passes) + hiding: Python function and CLI
ai_model/sensitive.py    Rules for sensitive text
app.py                   Flask: serves site/ and the /api/blur API
site/                    The web demo (GitHub Pages)
  index.html             UI: samples, screen grab, compare slider, styles, Leak hunt
  sensitive.js           Same rules in JavaScript
  samples/               Synthetic frames + the position of every planted leak
  kit/arcade.js          Shared XP / badges / top bar for all the demos
scripts/make_samples.py  Draws the sample frames (all data is fake)
tests/test_sensitive.py  Rule tests
backend/index.js         Express API for the Twitch extension (POST /detect-blur runs the Python script)
frontend/App.jsx         React panel for the extension
Dockerfile               Web demo + API on one port (http://localhost:7860)
```

## API

| Method | Endpoint | Body | Response |
|---|---|---|---|
| `POST` | `/api/blur` | `multipart/form-data`: `image`, `mode` (`smart` / `all`), `style` (`blur` / `pixelate` / `bar`), `min_conf` (default 45), `kernel` (odd, default 99) | `{ "regions": 9, "items": [{ "category": "email", "text": "...", "box": [x1, y1, x2, y2] }], "words": [...], "image": "<base64 jpeg>" }` |
| `GET` | `/api/health` | – | `{ "status": "ok" }` |

## Tests

```bash
pip install pytest
python -m pytest tests
```

## Roadmap

- Capture frames live from OBS instead of single screenshots.
- Track hidden regions between frames so they don't flicker.
- Package the React panel as a real Twitch Extension.

## Tech stack

Python · OpenCV · Tesseract OCR (pytesseract, Tesseract.js) · Flask · Canvas · Node.js / Express · React · Docker

## License

[MIT](LICENSE)

---

## Author

**Ismail Mouyahada**, software engineer and DevOps engineer: CI/CD, Kubernetes, cloud platforms and open-source security tools. Open to DevOps, platform engineering and software roles.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-ismail--mouyahada-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/ismail-mouyahada)
[![GitHub](https://img.shields.io/badge/GitHub-ghostland--dev-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/ghostland-dev)
[![Website](https://img.shields.io/badge/Website-ismail--mouyahada.com-111111?style=for-the-badge&logo=googlechrome&logoColor=white)](https://www.ismail-mouyahada.com)
