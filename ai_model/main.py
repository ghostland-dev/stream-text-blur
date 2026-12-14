"""Find text in a stream frame with Tesseract OCR and blur it with OpenCV."""
import argparse

import cv2
import numpy as np
import pytesseract


def blur_text(image: np.ndarray, min_conf: float = 60, kernel: int = 99, padding: int = 4):
    """Blur every word Tesseract reads with a confidence above `min_conf`.

    Returns the blurred image and the list of boxes that were blurred.
    """
    kernel = kernel if kernel % 2 == 1 else kernel + 1  # GaussianBlur needs an odd size
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)

    out = image.copy()
    h_img, w_img = out.shape[:2]
    boxes = []
    for i, text in enumerate(data["text"]):
        if not text.strip() or float(data["conf"][i]) < min_conf:
            continue
        x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
        x1, y1 = max(x - padding, 0), max(y - padding, 0)
        x2, y2 = min(x + w + padding, w_img), min(y + h + padding, h_img)
        out[y1:y2, x1:x2] = cv2.GaussianBlur(out[y1:y2, x1:x2], (kernel, kernel), 30)
        boxes.append({"text": text, "conf": float(data["conf"][i]), "box": [x1, y1, x2, y2]})
    return out, boxes


def detect_text(image_path: str, output_path: str = "output.jpg", min_conf: float = 60):
    image = cv2.imread(image_path)
    if image is None:
        raise SystemExit(f"Could not read {image_path}")
    blurred, boxes = blur_text(image, min_conf)
    cv2.imwrite(output_path, blurred)
    print(f"Blurred {len(boxes)} text region(s) -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="input.jpg", help="frame to process")
    parser.add_argument("-o", "--output", default="output.jpg")
    parser.add_argument("--min-conf", type=float, default=60, help="OCR confidence threshold (0-100)")
    args = parser.parse_args()
    detect_text(args.input, args.output, args.min_conf)
