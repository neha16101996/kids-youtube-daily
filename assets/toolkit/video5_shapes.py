"""Video 5 (16:9): Learn Shapes with the Fruit Babies. Narrated, interactive ("Can you say circle?").
Run: .\\voice_lines.ps1 -Name shapes   then   python video5_shapes.py"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, font, load_voice,
                      mouth_levels, music_bed, paste_squash, pop, sprite_set, text_scaled,
                      tint, vgradient, write_wav)

W, H = 1920, 1080
OUT = "output/05_Learn_Shapes_Fruit_Babies.mp4"
DARK = (60, 40, 80)

COLORS = [  # word, rgb, fruit, sentence, shape
    ("CIRCLE", (60, 130, 230), "orange", "Sunny is round like a circle!", "circle"),
    ("SQUARE", (232, 52, 64), "apple", "Appy found a square!", "square"),
    ("TRIANGLE", (90, 180, 60), "strawberry", "Berry looks like a triangle!", "triangle"),
    ("STAR", (250, 190, 20), "blueberry", "Bobo has a star on top!", "star"),
    ("HEART", (240, 90, 160), "grapes", "Gigi is holding a heart!", "heart"),
    ("RECTANGLE", (150, 70, 200), "banana", "Nana found a rectangle!", "rectangle"),
]
PAUSE = 1.7  # time for kids to say the colour


# ---------------------------------------------------------------- timeline

def build():
    clips = {i: load_voice("shapes", i) for i in range(28)}
    L = {i: len(c) / SR for i, c in clips.items()}
    ev = []  # (start, clip)
    tl = {}
    t = 0.6
    ev.append((t, 0)); t += L[0] + 0.7
    tl["intro_end"] = t
    segs = []
    for c in range(6):
        s = t
        a = s + 0.5; ev.append((a, 1 + 3 * c))
        b = a + L[1 + 3 * c] + 0.5; ev.append((b, 2 + 3 * c))
        yay = b + L[2 + 3 * c] + PAUSE; ev.append((yay, 3 + 3 * c))
        e = yay + L[3 + 3 * c] + 0.7
        segs.append(dict(s=s, a=a, b=b, pause=b + L[2 + 3 * c], yay=yay, e=e))
        t = e
    tl["segs"] = segs
    tl["recap"] = t
    ev.append((t + 0.3, 19)); t += 0.3 + L[19] + 0.4
    recap_words = []
    for k in range(6):
        ev.append((t, 20 + k)); recap_words.append(t); t += L[20 + k] + 0.35
    tl["recap_words"] = recap_words
    t += 0.4
    tl["end"] = t
    ev.append((t, 26)); t += L[26] + 0.5
    tl["sub"] = t
    ev.append((t, 27)); t += L[27] + 1.2
    tl["dur"] = t
    return clips, ev, tl


def build_audio(clips, ev, tl, path):
    dur = tl["dur"]
    n = int(dur * SR) + SR
    voice = np.zeros(n)
    sfx = np.zeros(n)
    for st, i in ev:
        add(voice, clips[i], st)
    for sg in tl["segs"]:
        add(sfx, pop(), sg["s"] + 0.05)
        add(sfx, chime(), sg["yay"])
    for st in tl["recap_words"]:
        add(sfx, pop(0.15, 0.3), st)
    add(sfx, chime(), tl["end"])
    music = music_bed(dur, bpm=104)[:n]
    voice /= np.max(np.abs(voice))
    music *= 0.16 / np.max(np.abs(music))
    sfx *= 0.30 / np.max(np.abs(sfx))
    write_wav(path, voice * 0.85 + music + sfx, peak=0.95)
    return voice


# ---------------------------------------------------------------- visuals

random.seed(11)
BUBBLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(20, 70),
            random.uniform(20, 60), random.uniform(0, 6.28)) for _ in range(26)]
SPARKS = [(random.uniform(0, 2 * math.pi), random.uniform(160, 330), random.uniform(10, 22))
          for _ in range(16)]


def star_shape(d, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def splat(d, cx, cy, r, col, seed):
    rng = random.Random(seed)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    for _ in range(9):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.18, 0.32)
        dist = r * rng.uniform(0.85, 1.15)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    for _ in range(6):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.05, 0.1)
        dist = r * rng.uniform(1.3, 1.55)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)


FX = 520   # fruit centre x
TX = 1340  # text centre x


def shade(col):
    return tint(col, 0.55, (0, 0, 0))


def shape_points(kind, cx, cy, r, rot):
    a0 = math.radians(rot)
    def rotp(x, y):
        return (cx + x * math.cos(a0) - y * math.sin(a0), cy + x * math.sin(a0) + y * math.cos(a0))
    if kind == "square":
        pts = [(-r * 0.85, -r * 0.85), (r * 0.85, -r * 0.85), (r * 0.85, r * 0.85), (-r * 0.85, r * 0.85)]
    elif kind == "rectangle":
        pts = [(-r * 1.15, -r * 0.65), (r * 1.15, -r * 0.65), (r * 1.15, r * 0.65), (-r * 1.15, r * 0.65)]
    elif kind == "triangle":
        pts = [(0, -r), (r * 0.98, r * 0.75), (-r * 0.98, r * 0.75)]
    elif kind == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((rr * math.cos(a), rr * math.sin(a) + r * 0.08))
    elif kind == "heart":
        pts = []
        for i in range(80):
            tt = 2 * math.pi * i / 80
            x = 16 * math.sin(tt) ** 3
            y = 13 * math.cos(tt) - 5 * math.cos(2 * tt) - 2 * math.cos(3 * tt) - math.cos(4 * tt)
            pts.append((x * r / 16, -y * r / 16 + r * 0.05))
    else:  # circle
        pts = [(r * math.cos(2 * math.pi * i / 90), r * math.sin(2 * math.pi * i / 90)) for i in range(90)]
    return [rotp(x, y) for x, y in pts]


def draw_shape(d, kind, cx, cy, r, col, rot=0):
    """Filled shape with a white outline and a soft darker drop shadow."""
    sh = shape_points(kind, cx + r * 0.06, cy + r * 0.08, r, rot)
    d.polygon(sh, fill=tint(col, 0.35, (255, 255, 255)))
    pts = shape_points(kind, cx, cy, r, rot)
    d.polygon(pts, fill=col)
    d.line(pts + pts[:2], fill=(255, 255, 255), width=max(2, int(r * 0.07)), joint="curve")


def shadow_text(img, xy, msg, size, scale, col):
    x, y = xy
    text_scaled(img, (x + 7 * scale, y + 9 * scale), msg, size, scale, shade(col), 10, shade(col))
    text_scaled(img, (x, y), msg, size, scale, col, 10, shade(col))


def rainbow_title(img, cx, y, msg, size, scale):
    if scale <= 0.02:
        return
    f = font(max(4, int(size * scale)))
    d = ImageDraw.Draw(img)
    total = f.getlength(msg)
    x = cx - total / 2
    k = 0
    for ch in msg:
        col = COLORS[k % 6][1] if ch != " " else (0, 0, 0)
        if ch != " ":
            d.text((x, y), ch, font=f, fill=col, anchor="lm",
                   stroke_width=max(1, int(10 * scale)), stroke_fill=(255, 255, 255))
            k += 1
        x += f.getlength(ch)


def main():
    clips, ev, tl = build()
    voice = build_audio(clips, ev, tl, "build/shapes.wav")
    mouths = mouth_levels(voice, tl["dur"])
    big = {c[2]: sprite_set(c[2], 460) for c in COLORS}
    small = {c[2]: sprite_set(c[2], 230) for c in COLORS}
    base_bg = (255, 248, 235)
    segs = tl["segs"]
    row_x = [260 + i * 280 for i in range(6)]

    vw = VideoWriter(OUT, W, H, "build/shapes.wav")
    n = int(tl["dur"] * FPS)
    cur_bg = np.array(base_bg, float)
    for fi in range(n):
        t = fi / FPS
        mouth = mouths[fi]
        active = None
        for ci, sg in enumerate(segs):
            if sg["s"] <= t < sg["e"]:
                active = ci
        target = np.array(tint(COLORS[active][1], 0.22, base_bg) if active is not None else base_bg, float)
        cur_bg += (target - cur_bg) * 0.12
        top = tuple(int(v) for v in cur_bg)
        img = Image.new("RGBA", (W, H), top + (255,))
        d = ImageDraw.Draw(img)

        for x, y, r, sp, ph in BUBBLES:
            yy = (y - t * sp) % (H + 200) - 100
            xx = x + 20 * math.sin(t + ph)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=tint((255, 255, 255), 0.55, top))

        # progress dots
        learned = sum(1 for sg in segs if t >= sg["yay"])
        for k in range(6):
            x = W / 2 - 250 + k * 100
            col = COLORS[k][1] if k < learned or t >= tl["recap"] else (225, 220, 215)
            rr = 26 if k != active else 26 + 5 * math.sin(t * 6)
            d.ellipse((x - rr, 70 - rr, x + rr, 70 + rr), fill=col, outline=(255, 255, 255), width=5)

        if t < tl["intro_end"]:
            sc = ease_out_back(t / 0.8)
            rainbow_title(img, W / 2, 300, "Learn Shapes!", 150, sc)
            text_scaled(img, (W / 2, 440), "with the Fruit Babies", 64, sc, DARK, 4, (255, 255, 255))
            for k, (word, col, fruit, _, shp) in enumerate(COLORS):
                p = ease_out_back((t - 0.3 - k * 0.15) / 0.5)
                if p <= 0.02:
                    continue
                h = abs(math.sin(t * 5 + k * 0.8)) * 30
                blink = ((t + k) % 3.4) < 0.12
                paste_squash(img, small[fruit][(blink, mouth)], row_x[k], 900 - h, p, p)

        elif active is not None:
            word, col, fruit, sentence, shp = COLORS[active]
            sg = segs[active]
            ls = t - sg["s"]
            p = ease_out_back(ls / 0.6)
            d = ImageDraw.Draw(img)
            sr = 250 * p
            if sr > 2:
                draw_shape(d, shp, FX, 500, sr, col, 5 * math.sin(t * 1.5))
            bounce = abs(math.sin(t * 3.2)) * 25
            blink = (t % 3.1) < 0.12
            spr = big[fruit][(blink, mouth)]
            if t >= sg["yay"]:
                bounce = abs(math.sin((t - sg["yay"]) * 9)) * 60 * math.exp(-(t - sg["yay"]) * 1.2)
            paste_squash(img, spr, FX + 230, 1000 - bounce, p * 0.62, p * 0.62, 5 * math.sin(t * 2))

            wp = ease_out_back((t - sg["a"]) / 0.5)
            if wp > 0.02:
                wsc = wp * (1 + 0.12 * math.exp(-(t - sg["yay"]) * 4) if t >= sg["yay"] else wp)
                shadow_text(img, (TX, 430), word, 165 if len(word) <= 6 else 125, wsc, col)
            if sg["a"] + 0.6 <= t < sg["b"]:
                text_scaled(img, (TX, 620), sentence, 54, 1, DARK, 3, (255, 255, 255))
            elif sg["b"] <= t < sg["yay"]:
                text_scaled(img, (TX, 620), f"Can you say {word.lower()}?", 62, 1, DARK, 4, (255, 255, 255))
                if t >= sg["pause"]:
                    bp = ease_out_back((t - sg["pause"]) / 0.4)
                    d = ImageDraw.Draw(img)
                    bw, bh = 380 * bp, 120 * bp
                    d.rounded_rectangle((TX - bw / 2, 760 - bh / 2, TX + bw / 2, 760 + bh / 2),
                                        int(55 * bp) or 1, fill=(255, 255, 255), outline=col, width=6)
                    dots = int((t - sg["pause"]) * 3) % 4
                    text_scaled(img, (TX, 760), "Your turn" + "." * dots, 56, bp, col, 0, col)
            elif t >= sg["yay"]:
                text_scaled(img, (TX, 640), "Yay! Great job!", 70, ease_out_back((t - sg["yay"]) / 0.4), col, 6, shade(col))
                k = t - sg["yay"]
                if k < 1.6:
                    d = ImageDraw.Draw(img)
                    for a, dist, r in SPARKS:
                        dd = dist * min(1, k * 2.5) + 40
                        star_shape(d, TX + dd * 1.6 * math.cos(a), 430 + dd * math.sin(a),
                                   r * (1 - k / 1.6), (255, 210, 60))

        elif t < tl["end"]:  # recap
            sc = ease_out_back((t - tl["recap"]) / 0.6)
            text_scaled(img, (W / 2, 260), "All together!", 110, sc, DARK, 8, (255, 255, 255))
            cur = -1
            for k, st in enumerate(tl["recap_words"]):
                if t >= st:
                    cur = k
            for k, (word, col, fruit, _, shp) in enumerate(COLORS):
                on = k == cur and t - tl["recap_words"][k] < 0.9
                s = 1.25 if on else 1.0
                h = 50 * abs(math.sin((t - tl["recap_words"][k]) * 7)) if on else 0
                blink = ((t + k) % 3.4) < 0.12
                draw_shape(ImageDraw.Draw(img), shp, row_x[k], 640 - h, 100 * s, col, 0)
                if k <= cur:
                    text_scaled(img, (row_x[k], 800), word, 50 if on else 40, 1, col, 4, shade(col))
        else:  # ending
            sc = ease_out_back((t - tl["end"]) / 0.6)
            rainbow_title(img, W / 2, 230, "Great job, friends!", 120, sc)
            for k, (word, col, fruit, _, shp) in enumerate(COLORS):
                h = abs(math.sin(t * 6 + k * 0.7)) * 45
                paste_squash(img, small[fruit][(False, 2 if (t * 4 + k) % 2 < 1 else 0)], row_x[k], 900 - h)
            if t >= tl["sub"]:
                s = ease_out_back((t - tl["sub"]) / 0.5) * (1 + 0.04 * math.sin(t * 6))
                d = ImageDraw.Draw(img)
                pw, ph = 560 * s, 150 * s
                d.rounded_rectangle((W / 2 - pw / 2, 460 - ph / 2, W / 2 + pw / 2, 460 + ph / 2),
                                    int(75 * s) or 1, fill=(230, 30, 40))
                text_scaled(img, (W / 2, 460), "SUBSCRIBE", 84, s, (255, 255, 255), 0, (255, 255, 255))

        fade = min(1.0, t / 0.4, (tl["dur"] - t) / 0.8)
        if fade < 1:
            img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0.0, fade))
        vw.write(img)
        for name, tt in (("intro", 3.0), ("say", segs[2]["pause"] + 0.5), ("yay", segs[3]["yay"] + 0.4),
                         ("recap", tl["recap_words"][3] + 0.2), ("end", tl["sub"] + 1.0)):
            if fi == int(tt * FPS):
                img.save(f"build/v5_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
