"""Rule tests for ai_model/sensitive.py (no OCR needed). Run: python -m pytest tests"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ai_model"))
from sensitive import classify  # noqa: E402


def line(text, y=0):
    words, x = [], 0
    for t in text.split(" "):
        words.append({"text": t, "box": [x, y, x + 10 * len(t), y + 20]})
        x += 10 * len(t) + 10
    return words


def found(text):
    return [(w["category"], w["text"]) for w in classify([line(text)])]


def test_common_leaks():
    assert found("alex.rivera@example. com") == [("email", "alex.rivera@example."), ("email", "com")]
    assert found("sam: server 198.51.100.77") == [("ip", "198.51.100.77")]
    assert found("Your code is 482913") == [("code", "482913")]
    assert found("Call me: +1 555-014-2398") == [("phone", "+1"), ("phone", "555-014-2398")]
    assert ("link", "discord.gg/x7Kq2mP") in found("sam: invite link discord.gg/x7Kq2mP")
    assert found("Born 14/03/1996") == [("date", "14/03/1996")]
    assert all(c == "bank" for c, _ in found("IBAN FR76 3000 6000 0112 3456 7890 189"))


def test_password_value_only():
    assert found("Password tulip-river-92") == [("secret", "tulip-river-92")]
    assert found("Your new SIM PIN is 4417") == [("code", "4417")]


def test_no_false_positives():
    for text in ["ready on http://localhost:3000", "ready on http://localhost: 3000", "Welcome to Ubuntu 24.04 LTS",
                 "SCORE 12 450", "kim: brb 5 min", "Estimated delivery: Thursday"]:
        assert found(text) == [], text


def test_label_and_value_in_two_columns():
    label = [{"text": "Password", "box": [90, 100, 180, 120]}]
    value = [{"text": "tulip-river-92", "box": [420, 100, 560, 120]}]
    other = [{"text": "WPA3", "box": [420, 160, 470, 180]}]
    out = classify([label, value, other])
    assert [(w["category"], w["text"]) for w in out] == [("secret", "tulip-river-92")]
