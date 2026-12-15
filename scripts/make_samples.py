"""
Generate the demo frames in site/samples/: fake stream screenshots with planted "leaks".
All data is fictional (example.com domains, TEST-NET IP ranges, 555 phone numbers).
Each image gets a JSON file with the box and category of every leak, used by the Leak Hunt game.

    python scripts/make_samples.py
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "samples")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
W, H = 1280, 720
random.seed(4)


def f(path, size):
    return ImageFont.truetype(path, size)


class Scene:
    def __init__(self, bg):
        self.img = Image.new("RGB", (W, H), bg)
        self.d = ImageDraw.Draw(self.img)
        self.leaks = []

    def text(self, xy, s, font, fill, leak=None):
        self.d.text(xy, s, font=font, fill=fill)
        if leak:
            x1, y1, x2, y2 = self.d.textbbox(xy, s, font=font)
            self.leaks.append({"category": leak, "box": [x1 - 3, y1 - 3, x2 + 3, y2 + 3]})

    def leak_after(self, xy, label, value, font, fill, vfill, cat):
        """Draw 'label value' and mark only the value as a leak."""
        self.text(xy, label, font, fill)
        w = self.d.textlength(label, font=font)
        self.text((xy[0] + w, xy[1]), value, font, vfill, cat)

    def chat(self, x, y, w, h):
        d = self.d
        d.rectangle([x, y, x + w, y + h], fill=(24, 24, 27))
        d.text((x + 16, y + 14), "STREAM CHAT", font=f(BOLD, 14), fill=(239, 239, 241))
        msgs = [("nightowl", "gg that was clean", (145, 71, 255)), ("pixelkid", "what keyboard is that?", (0, 200, 150)),
                ("mod_bot", "follow the rules pls", (255, 120, 80)), ("lazycat", "lol 1v5 clutch", (90, 160, 255)),
                ("sunny_d", "first time here, hi!", (255, 200, 60)), ("byte_me", "W stream", (240, 90, 160))]
        yy = y + 50
        for name, msg, col in msgs:
            d.text((x + 16, yy), name, font=f(BOLD, 13), fill=col)
            d.text((x + 16, yy + 18), msg, font=f(FONT, 13), fill=(220, 220, 225))
            yy += 48

    def save(self, name, title):
        os.makedirs(OUT, exist_ok=True)
        self.img.save(os.path.join(OUT, name + ".png"), optimize=True)
        t = self.img.copy()
        t.thumbnail((420, 420))
        t.save(os.path.join(OUT, name + "-thumb.jpg"), quality=80)
        with open(os.path.join(OUT, name + ".json"), "w") as fh:
            json.dump({"title": title, "width": W, "height": H, "leaks": self.leaks}, fh, indent=1)


def stripes(s, base, alt):
    for x in range(-H, W, 46):
        s.d.polygon([(x, 0), (x + 22, 0), (x + 22 + H, H), (x + H, H)], fill=alt)


def terminal():
    s = Scene((24, 26, 38))
    stripes(s, (24, 26, 38), (30, 33, 48))
    d = s.d
    d.rounded_rectangle([40, 40, 880, 560], 10, fill=(18, 18, 24), outline=(70, 72, 90))
    d.rectangle([41, 41, 879, 76], fill=(36, 38, 50))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([58 + i * 22, 52, 72 + i * 22, 66], fill=c)
    d.text((420, 50), "Terminal", font=f(BOLD, 15), fill=(200, 200, 210))
    m, g, w = f(MONO, 21), (120, 220, 140), (230, 230, 235)
    y = 100
    s.text((64, y), "$ git config user.email", m, w); y += 40
    s.text((64, y), "alex.rivera@example.com", m, g, "email"); y += 40
    s.text((64, y), "$ ssh deploy@203.0.113.42", m, w)
    x0 = 64 + d.textlength("$ ssh deploy@", font=m)
    s.leaks.append({"category": "ip", "box": [int(x0) - 3, y - 3, int(x0 + d.textlength("203.0.113.42", font=m)) + 3, y + 27]}); y += 40
    s.text((64, y), "Welcome to Ubuntu 24.04 LTS", m, g); y += 40
    s.leak_after((64, y), "$ export API_KEY=", "demo-4f9a2c71e8b3d6", m, w, (255, 200, 90), "secret"); y += 40
    s.leak_after((64, y), "Home address: ", "12 Baker Street, London", m, w, w, "address"); y += 40
    s.text((64, y), "$ npm run dev", m, w); y += 40
    s.text((64, y), "ready on http://localhost:3000", m, (150, 160, 255))
    d.rounded_rectangle([60, 590, 520, 680], 8, fill=(250, 250, 252))
    s.text((80, 604), "New message from Bank", f(BOLD, 18), (20, 20, 30))
    s.leak_after((80, 638), "Your code is ", "482913", f(FONT, 18), (60, 60, 70), (20, 20, 30), "code")
    s.chat(920, 0, 360, 720)
    s.save("terminal", "Terminal on stream")


def game():
    s = Scene((30, 60, 120))
    d = s.d
    for yy in range(H):  # sky gradient
        t = yy / H
        d.line([(0, yy), (W, yy)], fill=(int(40 + 180 * t), int(80 + 90 * t), int(170 - 40 * t)))
    d.polygon([(0, 520), (200, 330), (380, 480), (560, 300), (780, 500), (960, 360), (1280, 520), (1280, 720), (0, 720)], fill=(46, 64, 60))
    d.polygon([(0, 600), (300, 470), (640, 590), (980, 480), (1280, 600), (1280, 720), (0, 720)], fill=(34, 48, 40))
    d.ellipse([1040, 70, 1140, 170], fill=(255, 230, 150))
    hud = f(BOLD, 22)
    d.rounded_rectangle([24, 20, 300, 70], 8, fill=(0, 0, 0, 120))
    d.text((40, 32), "SCORE 12 450   ♥♥♥", font=hud, fill=(255, 255, 255))
    d.rectangle([560, 640, 720, 650], fill=(255, 255, 255))
    # phone notification
    d.rounded_rectangle([830, 24, 1256, 150], 14, fill=(250, 250, 252))
    d.ellipse([848, 44, 892, 88], fill=(37, 211, 102))
    s.text((906, 42), "WhatsApp · Mom", f(BOLD, 17), (20, 20, 25))
    s.leak_after((906, 70), "Your new SIM PIN is ", "4417", f(FONT, 17), (60, 60, 70), (20, 20, 25), "code")
    s.leak_after((906, 98), "Call me: ", "+1 555-014-2398", f(FONT, 17), (60, 60, 70), (20, 20, 25), "phone")
    # discord-like overlay
    d.rounded_rectangle([24, 520, 560, 690], 12, fill=(47, 49, 54))
    s.text((44, 536), "# voice-chat", f(BOLD, 16), (220, 221, 222))
    s.leak_after((44, 568), "sam: invite link ", "discord.gg/x7Kq2mP", f(FONT, 16), (220, 221, 222), (88, 166, 255), "link")
    s.leak_after((44, 598), "jo: my new email is ", "jo.martin@example.org", f(FONT, 16), (220, 221, 222), (220, 221, 222), "email")
    s.text((44, 628), "kim: brb 5 min", f(FONT, 16), (220, 221, 222))
    s.leak_after((44, 656), "sam: server ", "198.51.100.77", f(FONT, 16), (220, 221, 222), (220, 221, 222), "ip")
    s.save("game", "Game with notifications")


def webmail():
    s = Scene((240, 242, 246))
    d = s.d
    d.rectangle([0, 0, W, 54], fill=(222, 225, 232))
    d.rounded_rectangle([120, 12, 900, 42], 15, fill=(255, 255, 255))
    s.text((140, 17), "mail.example.com/inbox/4417", f(FONT, 16), (60, 64, 72))
    d.rectangle([0, 54, 250, H], fill=(230, 233, 240))
    for i, t in enumerate(["Inbox (3)", "Starred", "Sent", "Drafts", "Spam"]):
        d.text((28, 84 + i * 40), t, font=f(BOLD if i == 0 else FONT, 17), fill=(40, 44, 52))
    d.rectangle([270, 74, 1260, 700], fill=(255, 255, 255))
    s.text((300, 96), "Your order has shipped 📦".replace(" 📦", ""), f(BOLD, 26), (20, 24, 32))
    s.leak_after((300, 140), "From: ", "billing@shop.example.com", f(FONT, 17), (90, 96, 108), (90, 96, 108), "email")
    s.leak_after((300, 168), "To: ", "chris.nguyen@example.net", f(FONT, 17), (90, 96, 108), (90, 96, 108), "email")
    body = f(FONT, 19)
    y = 220
    s.text((300, y), "Hi Chris, thanks for your order!", body, (30, 34, 42)); y += 40
    s.leak_after((300, y), "Order number: ", "4417-2290-1186", body, (30, 34, 42), (30, 34, 42), "code"); y += 36
    s.leak_after((300, y), "Deliver to: ", "742 Evergreen Terrace, Springfield", body, (30, 34, 42), (30, 34, 42), "address"); y += 36
    s.leak_after((300, y), "Phone: ", "(555) 867-5309", body, (30, 34, 42), (30, 34, 42), "phone"); y += 36
    s.leak_after((300, y), "Paid from IBAN ", "FR76 3000 6000 0112 3456 7890 189", body, (30, 34, 42), (30, 34, 42), "bank"); y += 56
    s.text((300, y), "Estimated delivery: Thursday", body, (30, 34, 42)); y += 36
    s.text((300, y), "Track your parcel in the app.", body, (30, 34, 42))
    s.save("webmail", "Webmail left open")


def settings():
    s = Scene((32, 33, 36))
    d = s.d
    d.rounded_rectangle([60, 50, 760, 670], 14, fill=(44, 45, 50), outline=(70, 70, 78))
    s.text((90, 74), "Settings  ›  Wi-Fi", f(BOLD, 24), (240, 240, 244))
    row = f(FONT, 19)
    y = 140
    for label, value, cat in [("Network", "HOME-5G", None), ("Password", "tulip-river-92", "secret"),
                              ("Security", "WPA3", None), ("IPv4 address", "192.168.1.37", "ip"),
                              ("Public IP", "198.51.100.23", "ip"), ("Router", "192.168.1.1", "ip"),
                              ("MAC address", "3C:22:FB:7A:01:9E", "id")]:
        d.line([(90, y + 44), (730, y + 44)], fill=(62, 63, 70))
        s.text((90, y + 8), label, row, (170, 172, 180))
        s.text((420, y + 8), value, row, (240, 240, 244), cat)
        y += 62
    # profile card
    d.rounded_rectangle([800, 50, 1230, 400], 14, fill=(44, 45, 50), outline=(70, 70, 78))
    d.ellipse([830, 80, 910, 160], fill=(120, 90, 220))
    d.text((856, 100), "MB", font=f(BOLD, 28), fill=(255, 255, 255))
    s.text((930, 92), "Maya Brooks", f(BOLD, 22), (240, 240, 244))
    s.text((930, 124), "maya.b@example.com", f(FONT, 16), (170, 172, 180), "email")
    s.leak_after((830, 190), "Phone  ", "+44 7700 900123", row, (170, 172, 180), (240, 240, 244), "phone")
    s.leak_after((830, 236), "Born  ", "14/03/1996", row, (170, 172, 180), (240, 240, 244), "date")
    s.text((830, 282), "Plan  Pro", row, (170, 172, 180))
    s.chat(800, 430, 430, 270)
    s.save("settings", "Settings screen")


if __name__ == "__main__":
    terminal()
    game()
    webmail()
    settings()
    print("saved to", OUT)
