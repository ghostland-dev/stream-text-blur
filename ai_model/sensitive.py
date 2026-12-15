"""Sensitive-text rules (same rules as site/sensitive.js).

Words are grouped into OCR lines; every regex match marks the words it touches.
"""
import re

RULES = [
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\. ?[A-Za-z]{2,}")),  # OCR sometimes reads "example. com"
    # The value must look like a secret (digit, dash, underscore or 8+ chars), so "PIN is" doesn't match.
    ("secret", re.compile(r"\b(?:pass(?:word)?|passwd|pwd|token|secret|api[_ -]?key|access[_ -]?key|pin)\b\s*[:=]?\s*(\S*[\d_=-]\S*|\S{8,})", re.I)),
    ("bank", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b")),
    ("card", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
    ("ip", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("id", re.compile(r"\b(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}\b", re.I)),
    ("phone", re.compile(r"(?:\+\d{1,3}[ .-]?)?\(?\d{2,4}\)?[ .-]?\d{3,4}[ .-]?\d{3,4}\b")),
    ("link", re.compile(r"\b(?:discord\.gg|bit\.ly|t\.me|wa\.me|chat\.whatsapp\.com)/\S+|https?://\S*[?&](?:token|key|code|session)=\S+", re.I)),
    ("address", re.compile(r"\b\d{1,5},?\s+(?:[A-Z][a-zé]+\s){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Boulevard|Blvd|Drive|Dr|Terrace|Way|Place|Court|Ct|Square|Sq|Rue|Allée|Chemin|Impasse)\b[^|]*")),
    ("date", re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-](?:19|20)\d{2}\b")),
    ("code", re.compile(r"(?<![:./\d])(?<!: )\b\d{4,8}\b(?![.:\d])")),  # not ports (":3000") or versions
]


KEYWORD = re.compile(r"^(?:pass(?:word)?|passwd|pwd|pin|token|secret|api[_ -]?key|access[_ -]?key)[:=]?$", re.I)
SECRET_VALUE = re.compile(r"^(?:\S*[\d_=-]\S*|\S{8,})$")


def _value_right_of(kw, words):
    """The nearest word to the right of a label on the same row (settings screens put values in another column)."""
    x0, y0, x1, y1 = kw["box"]
    h = y1 - y0
    best = None
    for w in words:
        a0, b0, a1, b1 = w["box"]
        if a0 <= x1 or a0 - x1 > 25 * h:
            continue
        if min(y1, b1) - max(y0, b0) < 0.5 * min(h, b1 - b0):
            continue
        if best is None or a0 < best["box"][0]:
            best = w
    return best


def classify(lines):
    """lines: list of lists of word dicts {text, box}. Returns the sensitive words with a 'category' key."""
    out = []
    for words in lines:
        words = [w for w in words if w["text"].strip()]
        if not words:
            continue
        s, spans = "", []
        for w in words:
            t = w["text"].strip()
            spans.append((len(s), len(s) + len(t)))
            s += t + " "
        cat = [None] * len(words)
        for name, rx in RULES:
            for m in rx.finditer(s):
                # Rules with a group hide only the group (the value after "Password", not the label).
                a, b = m.span(1) if rx.groups else (m.start(), m.start() + len(m.group(0).rstrip()))
                for i, (x, y) in enumerate(spans):
                    if cat[i] is None and x < b and y > a:
                        cat[i] = name
        out += [dict(w, category=c) for w, c in zip(words, cat) if c]
    flagged = {id(w) for w in out}
    everything = [w for line in lines for w in line if w["text"].strip()]
    for w in everything:
        if KEYWORD.match(w["text"].strip()):
            v = _value_right_of(w, everything)
            if v is not None and SECRET_VALUE.match(v["text"].strip()) and not any(o["box"] == v["box"] for o in out):
                out.append(dict(v, category="secret"))
    return out
