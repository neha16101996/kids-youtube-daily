"""Video 13 (16:9): Learn Christmas Words with the Fruit Babies. Narrated, interactive ("Can you say apple?").
Run: .\\voice_lines.ps1 -Name xmas   then   python video13_xmas_words.py"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, font, load_voice,
                      mouth_levels, music_bed, paste_squash, pop, text_scaled,
                      tint, vgradient, write_wav)
from xmaskit import xmas_set

HATS = ["apple+hat", "orange+hat", "banana+hat", "strawberry+hat", "pear+hat", "grapes+hat"]
W, H = 1920, 1080
OUT = "output/13_Learn_Christmas_Words_Fruit_Babies.mp4"
DARK = (60, 40, 80)

COLORS = [  # word, rgb, fruit, sentence
    ("TREE", (40, 160, 80), "tree", "A green Christmas tree!"),
    ("STAR", (245, 180, 20), "star", "A shiny golden star!"),
    ("BELL", (235, 130, 30), "bell", "Ding dong! A golden bell!"),
    ("GIFT", (150, 70, 200), "gift", "A gift with a big bow!"),
    ("SNOWMAN", (70, 170, 215), "snowman", "A happy little snowman!"),
    ("CANDY CANE", (225, 45, 60), "candy", "A stripy candy cane!"),
]
PAUSE = 1.7  # time for kids to say the colour


# ---------------------------------------------------------------- timeline

def build():
    clips = {i: load_voice("xmas", i) for i in range(28)}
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
BUBBLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(6, 18),
            random.uniform(20, 60), random.uniform(0, 6.28)) for _ in range(70)]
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
    voice = build_audio(clips, ev, tl, "build/xmas.wav")
    mouths = mouth_levels(voice, tl["dur"])
    big = {c[2]: xmas_set(c[2], 460) for c in COLORS}
    small = {c[2]: xmas_set(c[2], 230) for c in COLORS}
    hats = [xmas_set(k, 270) for k in HATS]
    base_bg = (205, 230, 250)
    segs = tl["segs"]
    row_x = [260 + i * 280 for i in range(6)]

    vw = VideoWriter(OUT, W, H, "build/xmas.wav")
    n = int(tl["dur"] * FPS)
    cur_bg = np.array(base_bg, float)
    for fi in range(n):
        t = fi / FPS
        mouth = mouths[fi]
        active = None
        for ci, sg in enumerate(segs):
            if sg["s"] <= t < sg["e"]:
                active = ci
        target = np.array(tint(COLORS[active][1], 0.25, (255, 248, 235)) if active is not None else base_bg, float)
        cur_bg += (target - cur_bg) * 0.12
        top = tuple(int(v) for v in cur_bg)
        img = Image.new("RGBA", (W, H), top + (255,))
        d = ImageDraw.Draw(img)

        for x, y, r, sp, ph in BUBBLES:
            yy = (y + t * sp * 2) % (H + 200) - 100
            xx = x + 20 * math.sin(t + ph)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=tint((255, 255, 255), 0.85, top))

        # progress dots
        learned = sum(1 for sg in segs if t >= sg["yay"])
        for k in range(6):
            x = W / 2 - 250 + k * 100
            col = COLORS[k][1] if k < learned or t >= tl["recap"] else (225, 220, 215)
            rr = 26 if k != active else 26 + 5 * math.sin(t * 6)
            d.ellipse((x - rr, 70 - rr, x + rr, 70 + rr), fill=col, outline=(255, 255, 255), width=5)

        if t < tl["intro_end"]:
            sc = ease_out_back(t / 0.8)
            rainbow_title(img, W / 2, 300, "Christmas Words!", 140, sc)
            text_scaled(img, (W / 2, 440), "with the Fruit Babies", 64, sc, DARK, 4, (255, 255, 255))
            for k, (word, col, fruit, _) in enumerate(COLORS):
                p = ease_out_back((t - 0.3 - k * 0.15) / 0.5)
                if p <= 0.02:
                    continue
                h = abs(math.sin(t * 5 + k * 0.8)) * 30
                blink = ((t + k) % 3.4) < 0.12
                paste_squash(img, hats[k][(blink, mouth)], row_x[k], 940 - h, p, p)

        elif active is not None:
            word, col, fruit, sentence = COLORS[active]
            sg = segs[active]
            ls = t - sg["s"]
            p = ease_out_back(ls / 0.6)
            d = ImageDraw.Draw(img)
            sr = 290 * p
            if sr > 2:
                splat(d, FX, 560, sr, col, active)
                ir = sr * 0.78
                d.ellipse((FX - ir, 560 - ir, FX + ir, 560 + ir), fill=(255, 255, 255))
            bounce = abs(math.sin(t * 3.2)) * 25
            blink = (t % 3.1) < 0.12
            spr = big[fruit][(blink, mouth)]
            if t >= sg["yay"]:
                bounce = abs(math.sin((t - sg["yay"]) * 9)) * 60 * math.exp(-(t - sg["yay"]) * 1.2)
            paste_squash(img, spr, FX, 780 - bounce, p * 0.9, p * 0.9, 5 * math.sin(t * 2))

            wp = ease_out_back((t - sg["a"]) / 0.5)
            if wp > 0.02:
                wsc = wp * (1 + 0.12 * math.exp(-(t - sg["yay"]) * 4) if t >= sg["yay"] else wp)
                shadow_text(img, (TX, 430), word, 165 if len(word) <= 6 else 118 if len(word) <= 8 else 98, wsc, col)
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
            for k, (word, col, fruit, _) in enumerate(COLORS):
                on = k == cur and t - tl["recap_words"][k] < 0.9
                s = 1.25 if on else 1.0
                h = 50 * abs(math.sin((t - tl["recap_words"][k]) * 7)) if on else 0
                blink = ((t + k) % 3.4) < 0.12
                paste_squash(img, small[fruit][(blink, mouth if on else 0)], row_x[k], 760 - h, s, s)
                if k <= cur:
                    text_scaled(img, (row_x[k], 840), word, (56 if on else 46) if len(word) <= 6 else (40 if on else 33), 1, col, 4, shade(col))
        else:  # ending
            sc = ease_out_back((t - tl["end"]) / 0.6)
            rainbow_title(img, W / 2, 230, "Great job, friends!", 120, sc)
            for k, (word, col, fruit, _) in enumerate(COLORS):
                h = abs(math.sin(t * 6 + k * 0.7)) * 45
                paste_squash(img, hats[k][(False, 2 if (t * 4 + k) % 2 < 1 else 0)], row_x[k], 900 - h)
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
        for name, tt in (("intro", 3.0), ("say", segs[5]["pause"] + 0.5), ("yay", segs[3]["yay"] + 0.4),
                         ("recap", tl["recap_words"][3] + 0.2), ("end", tl["sub"] + 1.0)):
            if fi == int(tt * FPS):
                img.save(f"build/v13_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
