"""Find text in a stream frame with Tesseract OCR and hide it with OpenCV.

By default only sensitive text is hidden (emails, IPs, phone numbers, codes, addresses, keys...).
Use --all to hide every word.
"""
import argparse

import cv2
import numpy as np
import pytesseract

try:
    from sensitive import classify
except ImportError:  # imported as ai_model.main
    from .sensitive import classify


def _read(gray, scale, min_conf):
    data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
    lines = {}
    for i, text in enumerate(data["text"]):
        if not text.strip() or float(data["conf"][i]) < min_conf:
            continue
        x, y, w, h = (data[k][i] // scale for k in ("left", "top", "width", "height"))
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        lines.setdefault(key, []).append({"text": text, "conf": float(data["conf"][i]), "box": [x, y, x + w, y + h]})
    return list(lines.values())


def _overlap(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy > 0.3 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))


def ocr_lines(image: np.ndarray, min_conf: float = 45):
    """Run Tesseract and return the words grouped by line, as dicts {text, conf, box}.

    Two passes: the greyscale frame, then the negative of its brightest channel (HSV value),
    which catches light and coloured text on dark panels (chat overlays, links, terminals).
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    scale = 2 if gray.shape[1] < 1400 else 1  # small UI text reads much better upscaled
    if scale > 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    value = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)[:, :, 2]
    if scale > 1:
        value = cv2.resize(value, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    lines = _read(gray, scale, min_conf)
    seen = [w["box"] for line in lines for w in line]
    for line in _read(255 - value, scale, min_conf):
        new = [w for w in line if not any(_overlap(w["box"], b) for b in seen)]
        if new:
            lines.append(new)
    return lines


def hide(image: np.ndarray, boxes, style: str = "blur", kernel: int = 99, padding: int = 4):
    out = image.copy()
    h_img, w_img = out.shape[:2]
    kernel = kernel if kernel % 2 == 1 else kernel + 1  # GaussianBlur needs an odd size
    for b in boxes:
        x1, y1, x2, y2 = b["box"]
        x1, y1 = max(x1 - padding, 0), max(y1 - padding, 0)
        x2, y2 = min(x2 + padding, w_img), min(y2 + padding, h_img)
        if x2 <= x1 or y2 <= y1:
            continue
        roi = out[y1:y2, x1:x2]
        if style == "pixelate":
            cell = max(4, kernel // 8)
            small = cv2.resize(roi, (max(1, roi.shape[1] // cell), max(1, roi.shape[0] // cell)), interpolation=cv2.INTER_AREA)
            out[y1:y2, x1:x2] = cv2.resize(small, (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_NEAREST)
        elif style == "bar":
            out[y1:y2, x1:x2] = 0
        else:
            out[y1:y2, x1:x2] = cv2.GaussianBlur(cv2.GaussianBlur(roi, (kernel, kernel), 0), (kernel, kernel), 0)
        b["box"] = [x1, y1, x2, y2]
    return out


def blur_text(image: np.ndarray, min_conf: float = 45, kernel: int = 99, padding: int = 4,
              mode: str = "smart", style: str = "blur"):
    """Hide sensitive words (mode='smart') or every word (mode='all').

    Returns the processed image and the list of hidden words {text, conf, box, category}.
    """
    lines = ocr_lines(image, min_conf)
    if mode == "all":
        boxes = [dict(w, category="text") for line in lines for w in line]
    else:
        boxes = classify(lines)
    return hide(image, boxes, style, kernel, padding), boxes


def detect_text(image_path: str, output_path: str = "output.jpg", min_conf: float = 45, mode: str = "smart"):
    image = cv2.imread(image_path)
    if image is None:
        raise SystemExit(f"Could not read {image_path}")
    blurred, boxes = blur_text(image, min_conf, mode=mode)
    cv2.imwrite(output_path, blurred)
    for b in boxes:
        print(f"  {b['category']:8} {b['text']}")
    print(f"Hid {len(boxes)} word(s) -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", default="input.jpg", help="frame to process")
    parser.add_argument("-o", "--output", default="output.jpg")
    parser.add_argument("--min-conf", type=float, default=45, help="OCR confidence threshold (0-100)")
    parser.add_argument("--all", action="store_true", help="hide every word, not only sensitive ones")
    args = parser.parse_args()
    detect_text(args.input, args.output, args.min_conf, "all" if args.all else "smart")
