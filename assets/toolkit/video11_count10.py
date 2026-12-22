"""Video 11 (16:9): Count to 10 with the Fruit Babies. Narrated, interactive ("Can you say seven?").
Run: .\\voice_lines.ps1 -Name count10   then   python video11_count10.py"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, font, load_voice,
                      mouth_levels, music_bed, paste_squash, pop, sprite_set, text_scaled,
                      tint, write_wav)

W, H = 1920, 1080
OUT = "output/11_Count_to_10_Fruit_Babies.mp4"
DARK = (60, 40, 80)

NUMS = [  # word, rgb, fruit, sentence
    ("ONE", (232, 52, 64), "apple", "One red apple!"),
    ("TWO", (255, 150, 20), "orange", "Two juicy oranges!"),
    ("THREE", (245, 190, 20), "banana", "Three yellow bananas!"),
    ("FOUR", (235, 60, 110), "strawberry", "Four sweet strawberries!"),
    ("FIVE", (110, 190, 50), "pear", "Five green pears!"),
    ("SIX", (70, 110, 225), "blueberry", "Six little blueberries!"),
    ("SEVEN", (150, 70, 200), "grapes", "Seven bunches of grapes!"),
    ("EIGHT", (232, 52, 64), "apple", "Eight shiny apples!"),
    ("NINE", (255, 150, 20), "orange", "Nine happy oranges!"),
    ("TEN", (235, 60, 110), "strawberry", "Ten yummy strawberries!"),
]
N = len(NUMS)
FX = 520   # fruit group centre x
TX = 1360  # text centre x


def _rows(counts, size, ys, gap):
    out = []
    for c, y in zip(counts, ys):
        for i in range(c):
            out.append(((i - (c - 1) / 2) * gap, y))
    return size, out


LAYOUT = {
    1: (440, [(0, 900)]),
    2: (330, [(-190, 820), (190, 820)]),
    3: (280, [(0, 580), (-200, 940), (200, 940)]),
    4: (260, [(-170, 580), (170, 580), (-170, 930), (170, 930)]),
    5: (230, [(-140, 580), (140, 580), (-270, 930), (0, 930), (270, 930)]),
    6: (230, [(-270, 580), (0, 580), (270, 580), (-270, 930), (0, 930), (270, 930)]),
    7: _rows([4, 3], 185, [590, 940], 200),
    8: _rows([4, 4], 185, [590, 940], 200),
    9: _rows([5, 4], 165, [590, 940], 175),
    10: _rows([5, 5], 165, [590, 940], 175),
}
PAUSE = 1.7
APPEAR = 0.26
# clip indices
I_TOGETHER = 1 + 3 * N
I_WORDS = I_TOGETHER + 1
I_GREAT = I_WORDS + N
I_SUB = I_GREAT + 1


def build():
    clips = {i: load_voice("count10", i) for i in range(I_SUB + 1)}
    L = {i: len(c) / SR for i, c in clips.items()}
    ev, tl = [], {}
    t = 0.6
    ev.append((t, 0)); t += L[0] + 0.7
    tl["intro_end"] = t
    segs = []
    for c in range(N):
        s = t
        a = s + 0.5; ev.append((a, 1 + 3 * c))
        b = max(a + L[1 + 3 * c] + 0.5, s + 0.3 + (c + 1) * APPEAR + 0.4); ev.append((b, 2 + 3 * c))
        yay = b + L[2 + 3 * c] + PAUSE; ev.append((yay, 3 + 3 * c))
        e = yay + L[3 + 3 * c] + 0.8
        segs.append(dict(s=s, a=a, b=b, pause=b + L[2 + 3 * c], yay=yay, e=e))
        t = e
    tl["segs"] = segs
    tl["recap"] = t
    ev.append((t + 0.3, I_TOGETHER)); t += 0.3 + L[I_TOGETHER] + 0.4
    recap_words = []
    for k in range(N):
        ev.append((t, I_WORDS + k)); recap_words.append(t); t += L[I_WORDS + k] + 0.3
    tl["recap_words"] = recap_words
    t += 0.4
    tl["end"] = t
    ev.append((t, I_GREAT)); t += L[I_GREAT] + 0.5
    tl["sub"] = t
    ev.append((t, I_SUB)); t += L[I_SUB] + 1.2
    tl["dur"] = t
    return clips, ev, tl


def build_audio(clips, ev, tl, path):
    dur = tl["dur"]
    n = int(dur * SR) + SR
    voice, sfx = np.zeros(n), np.zeros(n)
    for st, i in ev:
        add(voice, clips[i], st)
    for c, sg in enumerate(tl["segs"]):
        for k in range(c + 1):
            add(sfx, pop(0.15, 0.35), sg["s"] + 0.3 + k * APPEAR)
        add(sfx, chime(), sg["yay"])
    for st in tl["recap_words"]:
        add(sfx, pop(0.15, 0.3), st)
    add(sfx, chime(), tl["end"])
    prog = [([60, 64, 67], 48), ([55, 59, 62], 43), ([57, 60, 64], 45), ([53, 57, 60], 41)]
    music = music_bed(dur, bpm=102, prog=prog)[:n]
    voice /= np.max(np.abs(voice))
    music *= 0.16 / np.max(np.abs(music))
    sfx *= 0.30 / np.max(np.abs(sfx))
    write_wav(path, voice * 0.85 + music + sfx, peak=0.95)
    return voice


random.seed(31)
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
    x = cx - f.getlength(msg) / 2
    k = 0
    for ch in msg:
        if ch != " ":
            d.text((x, y), ch, font=f, fill=NUMS[k % 7][1], anchor="lm",
                   stroke_width=max(1, int(10 * scale)), stroke_fill=(255, 255, 255))
            k += 1
        x += f.getlength(ch)


def main():
    clips, ev, tl = build()
    voice = build_audio(clips, ev, tl, "build/count10.wav")
    mouths = mouth_levels(voice, tl["dur"])
    group = {c: sprite_set(NUMS[c][2], LAYOUT[c + 1][0]) for c in range(N)}
    distinct = [NUMS[k][2] for k in range(7)]
    show = {f: sprite_set(f, 210) for f in distinct}
    tiny = {f: sprite_set(f, 150) for f in distinct}
    base_bg = (255, 248, 235)
    segs = tl["segs"]
    row7 = [240 + i * 240 for i in range(7)]
    row10 = [150 + i * 180 for i in range(N)]

    vw = VideoWriter(OUT, W, H, "build/count10.wav")
    n = int(tl["dur"] * FPS)
    cur_bg = np.array(base_bg, float)
    for fi in range(n):
        t = fi / FPS
        mouth = mouths[fi]
        active = None
        for ci, sg in enumerate(segs):
            if sg["s"] <= t < sg["e"]:
                active = ci
        target = np.array(tint(NUMS[active][1], 0.2, base_bg) if active is not None else base_bg, float)
        cur_bg += (target - cur_bg) * 0.12
        top = tuple(int(v) for v in cur_bg)
        img = Image.new("RGBA", (W, H), top + (255,))
        d = ImageDraw.Draw(img)

        for x, y, r, sp, ph in BUBBLES:
            yy = (y - t * sp) % (H + 200) - 100
            xx = x + 20 * math.sin(t + ph)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=tint((255, 255, 255), 0.55, top))

        learned = sum(1 for sg in segs if t >= sg["yay"])
        for k in range(N):
            x = W / 2 - 360 + k * 80
            col = NUMS[k][1] if k < learned or t >= tl["recap"] else (225, 220, 215)
            rr = 24 if k != active else 24 + 5 * math.sin(t * 6)
            d.ellipse((x - rr, 60 - rr, x + rr, 60 + rr), fill=col, outline=(255, 255, 255), width=5)
            text_scaled(img, (x, 60), str(k + 1), 26, 1, (255, 255, 255), 0, (255, 255, 255))

        if t < tl["intro_end"]:
            sc = ease_out_back(t / 0.8)
            rainbow_title(img, W / 2, 300, "Count to 10!", 160, sc)
            text_scaled(img, (W / 2, 450), "with the Fruit Babies", 64, sc, DARK, 4, (255, 255, 255))
            for k, f in enumerate(distinct):
                p = ease_out_back((t - 0.3 - k * 0.12) / 0.5)
                if p <= 0.02:
                    continue
                h = abs(math.sin(t * 5 + k * 0.8)) * 30
                blink = ((t + k) % 3.4) < 0.12
                paste_squash(img, show[f][(blink, mouth)], row7[k], 930 - h, p, p)

        elif active is not None:
            word, col, fruit, sentence = NUMS[active]
            sg = segs[active]
            size, spots = LAYOUT[active + 1]
            for k, (dx, by) in enumerate(spots):
                st = sg["s"] + 0.3 + k * APPEAR
                p = ease_out_back((t - st) / 0.4)
                if p <= 0.02:
                    continue
                if t >= sg["yay"]:
                    h = abs(math.sin((t - sg["yay"]) * 9 + k * 0.6)) * 40 * math.exp(-(t - sg["yay"]) * 1.2)
                else:
                    h = abs(math.sin(t * 3.2 + k * 0.9)) * 12
                blink = ((t + k * 0.7) % 3.1) < 0.12
                paste_squash(img, group[active][(blink, mouth)], FX + dx, by - h, p, p,
                             4 * math.sin(t * 2 + k))
                bp = ease_out_back((t - st - 0.15) / 0.3)
                if bp > 0.02:
                    bx, byy = FX + dx + size * 0.38, by - size * 0.92 - h
                    rr = (30 if size > 200 else 25) * bp
                    d = ImageDraw.Draw(img)
                    d.ellipse((bx - rr, byy - rr, bx + rr, byy + rr), fill=(255, 255, 255), outline=col, width=5)
                    text_scaled(img, (bx, byy), str(k + 1), 40 if size > 200 else 32, bp, shade(col), 0, shade(col))

            wp = ease_out_back((t - sg["a"]) / 0.5)
            if wp > 0.02:
                wsc = wp * (1 + 0.12 * math.exp(-(t - sg["yay"]) * 4)) if t >= sg["yay"] else wp
                shadow_text(img, (TX, 270), str(active + 1), 260, wsc, col)
                shadow_text(img, (TX, 490), word, 130, wsc, col)
            if sg["a"] + 0.6 <= t < sg["b"]:
                text_scaled(img, (TX, 640), sentence, 58, 1, DARK, 3, (255, 255, 255))
            elif sg["b"] <= t < sg["yay"]:
                text_scaled(img, (TX, 640), f"Can you say {word.lower()}?", 62, 1, DARK, 4, (255, 255, 255))
                if t >= sg["pause"]:
                    bp = ease_out_back((t - sg["pause"]) / 0.4)
                    d = ImageDraw.Draw(img)
                    bw, bh = 380 * bp, 120 * bp
                    d.rounded_rectangle((TX - bw / 2, 790 - bh / 2, TX + bw / 2, 790 + bh / 2),
                                        int(55 * bp) or 1, fill=(255, 255, 255), outline=col, width=6)
                    dots = int((t - sg["pause"]) * 3) % 4
                    text_scaled(img, (TX, 790), "Your turn" + "." * dots, 56, bp, col, 0, col)
            elif t >= sg["yay"]:
                text_scaled(img, (TX, 660), "Yay! Great job!", 70, ease_out_back((t - sg["yay"]) / 0.4), col, 6, shade(col))
                k = t - sg["yay"]
                if k < 1.6:
                    d = ImageDraw.Draw(img)
                    for a, dist, r in SPARKS:
                        dd = dist * min(1, k * 2.5) + 40
                        star_shape(d, TX + dd * 1.6 * math.cos(a), 380 + dd * math.sin(a),
                                   r * (1 - k / 1.6), (255, 210, 60))

        elif t < tl["end"]:  # recap
            sc = ease_out_back((t - tl["recap"]) / 0.6)
            text_scaled(img, (W / 2, 260), "Count together!", 110, sc, DARK, 8, (255, 255, 255))
            cur = -1
            for k, st in enumerate(tl["recap_words"]):
                if t >= st:
                    cur = k
            for k, (word, col, fruit, _) in enumerate(NUMS):
                on = k == cur and t - tl["recap_words"][k] < 0.8
                s = 1.25 if on else 1.0
                h = 45 * abs(math.sin((t - tl["recap_words"][k]) * 7)) if on else 0
                blink = ((t + k) % 3.4) < 0.12
                paste_squash(img, tiny[fruit][(blink, mouth if on else 0)], row10[k], 740 - h, s, s)
                if k <= cur:
                    text_scaled(img, (row10[k], 840), str(k + 1), 84 if on else 66, 1, col, 6, shade(col))
        else:  # ending
            sc = ease_out_back((t - tl["end"]) / 0.6)
            rainbow_title(img, W / 2, 230, "Great job, friends!", 120, sc)
            for k, f in enumerate(distinct):
                h = abs(math.sin(t * 6 + k * 0.7)) * 45
                paste_squash(img, show[f][(False, 2 if (t * 4 + k) % 2 < 1 else 0)], row7[k], 930 - h)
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
        for name, tt in (("intro", 3.0), ("three", segs[2]["pause"] + 0.5), ("seven", segs[6]["pause"] + 0.4),
                         ("eight", segs[7]["yay"] + 0.4), ("nine", segs[8]["b"] + 0.2),
                         ("ten", segs[9]["pause"] + 0.3), ("recap", tl["recap_words"][7] + 0.2),
                         ("end", tl["sub"] + 1.0)):
            if fi == int(tt * FPS):
                img.save(f"build/v11_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
