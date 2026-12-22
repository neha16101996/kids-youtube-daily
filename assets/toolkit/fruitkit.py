"""Shared toolkit for the videos: fruit-baby characters,
text helpers, simple music synthesis and an FFmpeg video writer."""
import math
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT_BOLD = r"C:\Windows\Fonts\comicbd.ttf"
SR = 44100
FPS = 30

_font_cache = {}


def font(size):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(FONT_BOLD, size)
    return _font_cache[size]


# ---------------------------------------------------------------- drawing

def _leaf(d, cx, cy, length, width, angle, color, outline=None):
    """Pointed leaf shape centred at (cx, cy), rotated by angle (degrees)."""
    pts = []
    n = 24
    for i in range(n + 1):
        t = i / n
        x = (t - 0.5) * length
        y = math.sin(math.pi * t) * width / 2
        pts.append((x, y))
    for i in range(n, -1, -1):
        t = i / n
        x = (t - 0.5) * length
        y = -math.sin(math.pi * t) * width / 2
        pts.append((x, y))
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
    d.polygon(pts, fill=color, outline=outline)


def _face(d, cx, cy, s, blink=False, mouth=0, cheek=(255, 150, 170)):
    """Cute face. s = face scale in px. mouth: 0 smile, 1 small open, 2 wide open."""
    ex = 0.30 * s
    ew, eh = 0.13 * s, 0.17 * s
    dark = (40, 25, 35)
    for sx in (-1, 1):
        x = cx + sx * ex
        if blink:
            d.arc((x - ew, cy - eh * 0.6, x + ew, cy + eh * 0.9), 200, 340,
                  fill=dark, width=max(2, int(0.05 * s)))
        else:
            d.ellipse((x - ew, cy - eh, x + ew, cy + eh), fill=dark)
            r1 = 0.055 * s
            d.ellipse((x - ew * 0.45 - r1, cy - eh * 0.45 - r1,
                       x - ew * 0.45 + r1, cy - eh * 0.45 + r1), fill="white")
            r2 = 0.028 * s
            d.ellipse((x + ew * 0.35 - r2, cy + eh * 0.35 - r2,
                       x + ew * 0.35 + r2, cy + eh * 0.35 + r2), fill="white")
    # cheeks
    for sx in (-1, 1):
        x = cx + sx * 0.52 * s
        y = cy + 0.22 * s
        d.ellipse((x - 0.13 * s, y - 0.08 * s, x + 0.13 * s, y + 0.08 * s), fill=cheek)
    # mouth
    my = cy + 0.25 * s
    if mouth == 0:
        w = 0.22 * s
        d.arc((cx - w, my - w * 0.9, cx + w, my + w * 0.6), 25, 155,
              fill=dark, width=max(2, int(0.055 * s)))
    else:
        w = (0.15 if mouth == 1 else 0.21) * s
        h = (0.14 if mouth == 1 else 0.24) * s
        top = my - 0.04 * s
        d.chord((cx - w, top - h, cx + w, top + h), 0, 180, fill=(120, 20, 40))
        tw = w * 0.55
        d.chord((cx - tw, top + h * 0.35, cx + tw, top + h * 0.95 + h * 0.3), 180, 360,
                fill=(255, 110, 130))


def make_char(kind, size, blink=False, mouth=0):
    """Return an RGBA sprite (size x size) of a fruit baby character."""
    S = 2
    W = size * S
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if kind == "apple":
        red = (232, 52, 64)
        d.line((0.50 * W, 0.28 * W, 0.54 * W, 0.08 * W), fill=(110, 70, 40), width=int(0.045 * W))
        d.ellipse((0.10 * W, 0.22 * W, 0.62 * W, 0.94 * W), fill=red)
        d.ellipse((0.38 * W, 0.22 * W, 0.90 * W, 0.94 * W), fill=red)
        d.ellipse((0.18 * W, 0.30 * W, 0.82 * W, 0.96 * W), fill=red)
        d.ellipse((0.20 * W, 0.32 * W, 0.34 * W, 0.50 * W), fill=(250, 120, 125))
        _leaf(d, 0.66 * W, 0.14 * W, 0.26 * W, 0.12 * W, -20, (70, 180, 70))
        _face(d, 0.50 * W, 0.58 * W, 0.40 * W, blink, mouth, cheek=(255, 120, 140))
    elif kind == "orange":
        org = (255, 156, 20)
        d.ellipse((0.10 * W, 0.18 * W, 0.90 * W, 0.96 * W), fill=org)
        rng = np.random.default_rng(3)
        for _ in range(40):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0, 0.34) * W
            x, y = 0.5 * W + r * math.cos(a), 0.57 * W + r * math.sin(a)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(240, 135, 10))
        d.ellipse((0.20 * W, 0.28 * W, 0.34 * W, 0.44 * W), fill=(255, 200, 110))
        d.ellipse((0.47 * W, 0.17 * W, 0.53 * W, 0.22 * W), fill=(110, 80, 40))
        _leaf(d, 0.62 * W, 0.15 * W, 0.24 * W, 0.11 * W, -25, (70, 180, 70))
        _face(d, 0.50 * W, 0.58 * W, 0.40 * W, blink, mouth, cheek=(255, 120, 110))
    elif kind == "strawberry":
        red = (236, 40, 80)
        d.ellipse((0.12 * W, 0.24 * W, 0.88 * W, 0.70 * W), fill=red)
        d.polygon([(0.13 * W, 0.50 * W), (0.87 * W, 0.50 * W), (0.58 * W, 0.92 * W),
                   (0.50 * W, 0.95 * W), (0.42 * W, 0.92 * W)], fill=red)
        d.ellipse((0.40 * W, 0.84 * W, 0.60 * W, 0.97 * W), fill=red)
        seeds = [(0.25, 0.42), (0.75, 0.42), (0.20, 0.55), (0.80, 0.55), (0.30, 0.70),
                 (0.70, 0.70), (0.40, 0.82), (0.60, 0.82), (0.50, 0.88), (0.35, 0.33),
                 (0.65, 0.33), (0.50, 0.30)]
        for sx, sy in seeds:
            x, y = sx * W, sy * W
            d.ellipse((x - 6, y - 9, x + 6, y + 9), fill=(255, 225, 120))
        for ang in (-150, -115, -90, -65, -30):
            a = math.radians(ang)
            _leaf(d, 0.5 * W + 0.13 * W * math.cos(a), 0.25 * W + 0.09 * W * math.sin(a),
                  0.26 * W, 0.10 * W, ang, (60, 170, 70))
        _face(d, 0.50 * W, 0.53 * W, 0.36 * W, blink, mouth, cheek=(255, 140, 170))
    elif kind == "banana":
        yel = (255, 222, 60)
        cx, cy, R = 0.5 * W, 0.25 * W, 0.42 * W
        n = 160
        for i in range(n + 1):
            t = i / n
            a = math.radians(22 + 136 * t)
            x, y = cx + R * math.cos(a), cy + R * math.sin(a)
            r = 0.16 * W * math.sin(math.pi * t) ** 0.6 + 0.018 * W
            d.ellipse((x - r, y - r, x + r, y + r), fill=yel)
        for t in (0.0, 1.0):
            a = math.radians(22 + 136 * t)
            x, y = cx + R * math.cos(a), cy + R * math.sin(a)
            r = 0.028 * W
            d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 85, 40))
        _face(d, 0.50 * W, 0.64 * W, 0.28 * W, blink, mouth, cheek=(255, 170, 120))
    elif kind == "pear":
        grn = (150, 205, 70)
        d.line((0.50 * W, 0.24 * W, 0.47 * W, 0.08 * W), fill=(110, 70, 40), width=int(0.04 * W))
        d.ellipse((0.33 * W, 0.20 * W, 0.67 * W, 0.58 * W), fill=grn)
        d.polygon([(0.34 * W, 0.42 * W), (0.66 * W, 0.42 * W), (0.80 * W, 0.66 * W), (0.20 * W, 0.66 * W)], fill=grn)
        d.ellipse((0.15 * W, 0.42 * W, 0.85 * W, 0.97 * W), fill=grn)
        d.ellipse((0.26 * W, 0.50 * W, 0.38 * W, 0.66 * W), fill=(200, 235, 130))
        _leaf(d, 0.60 * W, 0.13 * W, 0.22 * W, 0.10 * W, -25, (60, 160, 60))
        _face(d, 0.50 * W, 0.68 * W, 0.36 * W, blink, mouth, cheek=(255, 150, 140))
    elif kind == "blueberry":
        blu = (80, 115, 225)
        d.ellipse((0.10 * W, 0.16 * W, 0.90 * W, 0.94 * W), fill=blu)
        d.ellipse((0.20 * W, 0.26 * W, 0.36 * W, 0.42 * W), fill=(150, 180, 250))
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 0.09 * W if i % 2 == 0 else 0.04 * W
            pts.append((0.5 * W + r * math.cos(a), 0.24 * W + r * math.sin(a)))
        d.polygon(pts, fill=(45, 60, 140))
        _face(d, 0.50 * W, 0.58 * W, 0.40 * W, blink, mouth, cheek=(255, 150, 190))
    elif kind == "grapes":
        dark, mid = (120, 55, 165), (155, 80, 200)
        d.line((0.50 * W, 0.22 * W, 0.53 * W, 0.06 * W), fill=(110, 70, 40), width=int(0.04 * W))
        _leaf(d, 0.66 * W, 0.12 * W, 0.26 * W, 0.12 * W, -15, (70, 170, 70))
        rows = [(0.30, [0.215, 0.405, 0.595, 0.785]),
                (0.46, [0.12, 0.31, 0.50, 0.69, 0.88]),
                (0.62, [0.215, 0.405, 0.595, 0.785]),
                (0.76, [0.31, 0.50, 0.69]),
                (0.875, [0.405, 0.595])]
        r = 0.115 * W
        k = 0
        for y, xs in rows:
            for x in xs:
                col = dark if k % 3 == 1 else mid
                d.ellipse((x * W - r, y * W - r, x * W + r, y * W + r), fill=col)
                d.ellipse((x * W - r * 0.55, y * W - r * 0.6, x * W - r * 0.25, y * W - r * 0.3),
                          fill=(205, 150, 235))
                k += 1
        d.ellipse((0.24 * W, 0.30 * W, 0.76 * W, 0.74 * W), fill=mid)
        _face(d, 0.50 * W, 0.52 * W, 0.32 * W, blink, mouth, cheek=(255, 150, 200))
    elif kind == "star":
        gold = (255, 214, 50)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 0.46 * W if i % 2 == 0 else 0.22 * W
            pts.append((0.5 * W + r * math.cos(a), 0.54 * W + r * math.sin(a)))
        d.polygon(pts, fill=gold)
        d.line(pts + pts[:2], fill=gold, width=int(0.06 * W), joint="curve")
        _face(d, 0.50 * W, 0.56 * W, 0.26 * W, blink, mouth, cheek=(255, 160, 120))
    else:
        raise ValueError(kind)

    return img.resize((size, size), Image.LANCZOS)


def sprite_set(kind, size):
    """Cache of sprites keyed by (blink, mouth)."""
    return {(b, m): make_char(kind, size, b, m) for b in (False, True) for m in (0, 1, 2)}


def paste_squash(canvas, spr, cx, bottom, sx=1.0, sy=1.0, angle=0.0):
    """Paste sprite with its bottom-centre at (cx, bottom), scaled/rotated."""
    w, h = spr.size
    nw, nh = max(1, int(w * sx)), max(1, int(h * sy))
    s = spr if (nw, nh) == (w, h) else spr.resize((nw, nh), Image.BILINEAR)
    if angle:
        s = s.rotate(angle, resample=Image.BICUBIC, expand=False)
    canvas.alpha_composite(s, (int(cx - nw / 2), int(bottom - nh)))


def text_center(d, xy, msg, size, fill=(255, 255, 255), stroke=8, stroke_fill=(60, 30, 90)):
    f = font(size)
    d.text(xy, msg, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)


def text_scaled(canvas, xy, msg, size, scale, fill, stroke, stroke_fill):
    """Draw text scaled around its centre (for pop-in effects)."""
    s = max(4, int(size * scale))
    d = ImageDraw.Draw(canvas)
    d.text(xy, msg, font=font(s), fill=fill, anchor="mm",
           stroke_width=max(1, int(stroke * scale)), stroke_fill=stroke_fill)


def vgradient(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None]
    top, bottom = np.array(top, float), np.array(bottom, float)
    rows = top + (bottom - top) * t
    arr = np.repeat(rows[:, None, :], w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    t = min(max(t, 0.0), 1.0)
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def ease_out_bounce(t):
    t = min(max(t, 0.0), 1.0)
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


# ---------------------------------------------------------------- audio

def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bell(freq, dur, amp=0.5):
    """Soft music-box / piano-like tone."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.45), (3, 0.18), (4, 0.10), (6, 0.04)):
        out += a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (2.2 + 1.3 * k))
    att = np.minimum(1, t / 0.006)
    return amp * out * att


def pad(freq, dur, amp=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.08) * np.exp(-t * 1.2)
    rel = np.minimum(1, (dur - t) / 0.08)
    out = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t)
    return amp * out * env * np.clip(rel, 0, 1)


def pluck(freq, dur, amp=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * 2 * freq * t)
           + 0.2 * np.sin(2 * np.pi * 3 * freq * t))
    return amp * out * np.exp(-t * 6) * np.minimum(1, t / 0.004)


def pop(dur=0.18, amp=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 18) + 250
    ph = 2 * np.pi * np.cumsum(f) / SR
    return amp * np.sin(ph) * np.exp(-t * 22)


def add(buf, sig, start):
    i = int(start * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def write_wav(path, buf, peak=0.89):
    m = np.max(np.abs(buf)) or 1.0
    data = (buf / m * peak * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def read_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def load_voice(name, i):
    """Voice clip build/<name>_<i>.wav with leading/trailing silence trimmed."""
    a = read_wav(f"build/{name}_{i:02d}.wav")
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 400): nz[-1] + 2000]


def mouth_levels(voice, duration):
    per = SR // FPS
    peak = np.max(np.abs(voice)) or 1.0
    out = []
    for fi in range(int(duration * FPS) + 1):
        seg = voice[fi * per:(fi + 1) * per] / peak
        r = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0
        out.append(2 if r > 0.12 else 1 if r > 0.04 else 0)
    return out


def chime(amp=0.3):
    out = np.zeros(int(1.2 * SR))
    for j, m in enumerate([84, 88, 91, 96]):
        s = bell(midi_hz(m), 0.9, amp)
        i = int(j * 0.07 * SR)
        out[i:i + len(s)] += s[: len(out) - i]
    return out


def music_bed(duration, bpm=100, prog=None, amp=1.0):
    """Original light ukulele-style backing loop."""
    beat = 60 / bpm
    prog = prog or [([60, 64, 67], 48), ([57, 60, 64], 45), ([53, 57, 60], 41), ([55, 59, 62], 43)]
    buf = np.zeros(int(duration * SR) + SR)
    b = 0
    while b * beat < duration - 0.5:
        notes, bass = prog[(b // 4) % len(prog)]
        if b % 2 == 0:
            add(buf, pluck(midi_hz(bass), beat * 2, 0.5 * amp), b * beat)
        for j, m in enumerate(notes):
            add(buf, pluck(midi_hz(m + 12), beat, 0.2 * amp), b * beat + j * 0.012)
            if b % 2:
                add(buf, pluck(midi_hz(m + 12), beat / 2, 0.12 * amp), b * beat + beat / 2 + j * 0.012)
        b += 1
    t = np.arange(len(buf)) / SR
    return buf * np.clip((duration - 0.3 - t) / 1.5, 0, 1) * np.clip(t / 0.5, 0, 1)


def tint(c, k, base=(255, 255, 255)):
    return tuple(int(base[i] + (c[i] - base[i]) * k) for i in range(3))


# ---------------------------------------------------------------- video

class VideoWriter:
    def __init__(self, path, w, h, audio_path):
        self.w, self.h = w, h
        cmd = [FFMPEG, "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
               "-i", audio_path,
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", path]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write(self, img):
        self.p.stdin.write(img.convert("RGB").tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()
        if self.p.returncode:
            raise RuntimeError("ffmpeg failed")
