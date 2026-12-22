"""Video 14 (Short, 9:16): Guess the Christmas Shadow! Silhouette quiz with 3 rounds.
Run: .\\voice_lines.ps1 -Name xmasguess   then   python video14_xmas_guess.py"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, load_voice, midi_hz,
                      mouth_levels, music_bed, paste_squash, pluck, pop,
                      text_scaled, write_wav)
from xmaskit import xmas_set

W, H = 1080, 1920
OUT = "output/14_Guess_the_Christmas_Shadow_Short.mp4"
ROUNDS = [("tree", "Christmas Tree!"), ("snowman", "Snowman!"), ("bell", "Jingle Bell!")]
HATS = ["apple+hat", "orange+hat", "grapes+hat"]
CX, CY = 540, 860
PURPLE = (10, 60, 35)
YELLOW = (255, 214, 50)


def build():
    clips = {i: load_voice("xmasguess", i) for i in range(8)}
    L = {i: len(c) / SR for i, c in clips.items()}
    ev, rounds = [], []
    t = 0.5
    ev.append((t, 0)); t += L[0] + 0.5
    intro_end = t
    for r in range(3):
        R = t
        ev.append((R + 0.3, 1 + 2 * r))
        q = R + 0.3 + L[1 + 2 * r] + 0.3
        reveal = q + 2.4
        ev.append((reveal + 0.15, 2 + 2 * r))
        e = reveal + 0.15 + L[2 + 2 * r] + 0.8
        rounds.append(dict(s=R, q=q, reveal=reveal, e=e))
        t = e
    end = t
    ev.append((end + 0.2, 7))
    dur = end + 0.2 + L[7] + 1.5
    return clips, ev, dict(intro_end=intro_end, rounds=rounds, end=end, dur=dur)


def build_audio(clips, ev, tl, path):
    n = int(tl["dur"] * SR) + SR
    voice, sfx = np.zeros(n), np.zeros(n)
    for st, i in ev:
        add(voice, clips[i], st)
    for rd in tl["rounds"]:
        add(sfx, pop(), rd["s"])
        for k in range(3):
            add(sfx, pluck(midi_hz(84 + k * 2), 0.3, 0.5), rd["q"] + k * 0.8)
        add(sfx, chime(0.4), rd["reveal"])
    add(sfx, chime(), tl["end"])
    prog = [([57, 60, 64], 45), ([53, 57, 60], 41), ([60, 64, 67], 48), ([55, 59, 62], 43)]
    music = music_bed(tl["dur"], bpm=118, prog=prog)[:n]
    voice /= np.max(np.abs(voice))
    music *= 0.17 / np.max(np.abs(music))
    sfx *= 0.32 / np.max(np.abs(sfx))
    write_wav(path, voice * 0.85 + music + sfx, peak=0.95)
    return voice


def silhouette(spr, col=(45, 25, 85)):
    a = spr.split()[3]
    s = Image.new("RGBA", spr.size, col + (255,))
    s.putalpha(a)
    return s


def rays(img, t):
    d = ImageDraw.Draw(img)
    n = 18
    R = 1800
    rot = t * 0.25
    for k in range(n):
        if k % 2:
            continue
        a0 = rot + 2 * math.pi * k / n
        a1 = rot + 2 * math.pi * (k + 1) / n
        d.polygon([(CX, CY), (CX + R * math.cos(a0), CY + R * math.sin(a0)),
                   (CX + R * math.cos(a1), CY + R * math.sin(a1))], fill=(45, 150, 95))


def star_shape(d, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)


random.seed(5)
SPARKS = [(random.uniform(0, 2 * math.pi), random.uniform(330, 520), random.uniform(16, 30),
           random.choice([YELLOW, (255, 255, 255), (255, 120, 170)])) for _ in range(22)]


def main():
    clips, ev, tl = build()
    voice = build_audio(clips, ev, tl, "build/xmasguess.wav")
    mouths = mouth_levels(voice, tl["dur"])
    sprites = {f: xmas_set(f, 560) for f, _ in ROUNDS}
    smalls = [xmas_set(f, 300) for f in HATS]
    sils = {f: silhouette(sprites[f][(False, 0)]) for f, _ in ROUNDS}

    vw = VideoWriter(OUT, W, H, "build/xmasguess.wav")
    n = int(tl["dur"] * FPS)
    for fi in range(n):
        t = fi / FPS
        img = Image.new("RGBA", (W, H), (25, 125, 75, 255))
        rays(img, t)
        d = ImageDraw.Draw(img)

        sc = ease_out_back(t / 0.7) * (1 + 0.03 * math.sin(t * 4))
        text_scaled(img, (W / 2, 250), "Christmas Shadows!", 92, sc, YELLOW, 12, PURPLE)

        rd_i = None
        for i, rd in enumerate(tl["rounds"]):
            if rd["s"] <= t < rd["e"]:
                rd_i = i

        if t < tl["intro_end"]:
            p = ease_out_back((t - 0.3) / 0.6)
            if p > 0.02:
                r = 380 * p
                d.ellipse((CX - r, CY - r, CX + r, CY + r), fill=(255, 255, 255), outline=YELLOW, width=18)
                text_scaled(img, (CX, CY), "?", 420, p * (1 + 0.06 * math.sin(t * 6)), PURPLE, 0, PURPLE)
            text_scaled(img, (W / 2, 1380), "Can you guess?", 84, ease_out_back((t - 0.6) / 0.6), (255, 255, 255), 8, PURPLE)

        elif rd_i is not None:
            rd = tl["rounds"][rd_i]
            fruit, name = ROUNDS[rd_i]
            text_scaled(img, (W / 2, 370), f"Round {rd_i + 1} of 3", 58, 1, (255, 255, 255), 5, PURPLE)
            p = ease_out_back((t - rd["s"]) / 0.5)
            r = 380 * p
            d.ellipse((CX - r, CY - r, CX + r, CY + r), fill=(255, 255, 255), outline=YELLOW, width=18)
            if t < rd["reveal"]:
                wob = 6 * math.sin(t * 5)
                paste_squash(img, sils[fruit], CX, CY + 280, p * 0.95, p * 0.95, wob)
                for k, (dx, dy) in enumerate(((-400, -300), (400, -250), (-380, 330), (390, 300))):
                    bob = 18 * math.sin(t * 4 + k)
                    text_scaled(img, (CX + dx, CY + dy + bob), "?", 130, p, YELLOW, 8, PURPLE)
                if t >= rd["q"]:
                    k = min(2, int((t - rd["q"]) / 0.8))
                    kp = ease_out_back(((t - rd["q"]) - k * 0.8) / 0.35)
                    text_scaled(img, (W / 2, 1400), str(3 - k), 230, kp, YELLOW, 12, PURPLE)
                else:
                    text_scaled(img, (W / 2, 1400), "What is this?", 86, ease_out_back((t - rd["s"] - 0.3) / 0.5), (255, 255, 255), 8, PURPLE)
            else:
                k = t - rd["reveal"]
                rp = ease_out_back(k / 0.45)
                bounce = abs(math.sin(k * 7)) * 50 * math.exp(-k * 1.5)
                blink = (t % 3.2) < 0.12
                paste_squash(img, sprites[fruit][(blink, mouths[fi])], CX, CY + 280 - bounce,
                             0.95 * (0.8 + 0.2 * rp), 0.95 * (0.8 + 0.2 * rp))
                if k < 1.5:
                    d = ImageDraw.Draw(img)
                    for a, dist, sr, col in SPARKS:
                        dd = dist * min(1, k * 3)
                        star_shape(d, CX + dd * math.cos(a), CY + dd * math.sin(a), sr * (1 - k / 1.5), col)
                text_scaled(img, (W / 2, 1400), name, 84, rp, YELLOW, 10, PURPLE)
                if k < 0.3:
                    a = int(255 * (1 - k / 0.3) * 0.8)
                    img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))
        else:
            k = t - tl["end"]
            for i, (fruit, _) in enumerate(ROUNDS):
                p = ease_out_back((k - i * 0.15) / 0.5)
                if p > 0.02:
                    h = abs(math.sin(t * 6 + i)) * 40
                    paste_squash(img, smalls[i][(False, 2 if (t * 4 + i) % 2 < 1 else 0)],
                                 220 + 320 * i, 1080 - h, p, p)
            text_scaled(img, (W / 2, 560), "Merry", 88, ease_out_back(k / 0.5), (255, 255, 255), 8, PURPLE)
            text_scaled(img, (W / 2, 670), "Christmas!", 88, ease_out_back(k / 0.5), (255, 255, 255), 8, PURPLE)
            s = ease_out_back((k - 1.2) / 0.5) * (1 + 0.04 * math.sin(t * 6))
            if s > 0.02:
                d = ImageDraw.Draw(img)
                pw, ph = 500 * s, 140 * s
                d.rounded_rectangle((W / 2 - pw / 2, 1260 - ph / 2, W / 2 + pw / 2, 1260 + ph / 2),
                                    int(70 * s) or 1, fill=(230, 30, 40))
                text_scaled(img, (W / 2, 1260), "SUBSCRIBE", 80, s, (255, 255, 255), 0, (255, 255, 255))

        fade = min(1.0, t / 0.3, (tl["dur"] - t) / 0.7)
        if fade < 1:
            img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0.0, fade))
        vw.write(img)
        rs = tl["rounds"]
        for name, tt in (("intro", 1.5), ("sil", rs[0]["q"] + 0.3), ("reveal", rs[1]["reveal"] + 0.6),
                         ("end", tl["end"] + 2.5)):
            if fi == int(tt * FPS):
                img.save(f"build/v14_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
