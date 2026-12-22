"""Video 10 (Short, 9:16): Find the Different One Part 2! Odd-one-out puzzle, 3 rounds.
Run: .\\voice_lines.ps1 -Name different2   then   python video10_different2.py"""
import math

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, load_voice, midi_hz,
                      mouth_levels, music_bed, paste_squash, pluck, pop, sprite_set,
                      text_scaled, write_wav)
from video4_guess import SPARKS, star_shape

W, H = 1080, 1920
OUT = "output/10_Find_the_Different_One_Part_2_Short.mp4"
# (same fruit, odd fruit, odd position 0..3, answer text)
ROUNDS = [("pear", "banana", 3, "The banana!"),
          ("strawberry", "blueberry", 1, "The blueberry!"),
          ("orange", "apple", 0, "The apple!")]
CELLS = [(330, 890), (750, 890), (330, 1275), (750, 1275)]  # centre-bottom of each fruit
BG = (240, 120, 70)
DARKT = (120, 40, 20)
YELLOW = (255, 214, 50)


def build():
    clips = {i: load_voice("different2", i) for i in range(8)}
    L = {i: len(c) / SR for i, c in clips.items()}
    ev, rounds = [], []
    t = 0.5
    ev.append((t, 0)); t += L[0] + 0.5
    intro_end = t
    for r in range(3):
        R = t
        ev.append((R + 0.4, 1 + 2 * r))
        q = R + 0.4 + L[1 + 2 * r] + 0.3
        reveal = q + 2.4
        ev.append((reveal + 0.15, 2 + 2 * r))
        e = reveal + 0.15 + L[2 + 2 * r] + 1.0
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
        for k in range(4):
            add(sfx, pop(0.15, 0.35), rd["s"] + k * 0.1)
        for k in range(3):
            add(sfx, pluck(midi_hz(84 + k * 2), 0.3, 0.5), rd["q"] + k * 0.8)
        add(sfx, chime(0.4), rd["reveal"])
    add(sfx, chime(), tl["end"])
    prog = [([60, 64, 67], 48), ([55, 59, 62], 43), ([57, 60, 64], 45), ([53, 57, 60], 41)]
    music = music_bed(tl["dur"], bpm=112, prog=prog)[:n]
    voice /= np.max(np.abs(voice))
    music *= 0.17 / np.max(np.abs(music))
    sfx *= 0.32 / np.max(np.abs(sfx))
    write_wav(path, voice * 0.85 + music + sfx, peak=0.95)
    return voice


def dots_bg(img, t):
    d = ImageDraw.Draw(img)
    for row in range(14):
        for col in range(8):
            x = col * 150 + (75 if row % 2 else 0) + (t * 20) % 150 - 75
            y = row * 150 + (t * 30) % 150 - 75
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(250, 145, 95))


def main():
    clips, ev, tl = build()
    voice = build_audio(clips, ev, tl, "build/different2.wav")
    mouths = mouth_levels(voice, tl["dur"])
    kinds = {k for r in ROUNDS for k in r[:2]}
    spr = {k: sprite_set(k, 300) for k in kinds}

    vw = VideoWriter(OUT, W, H, "build/different2.wav")
    n = int(tl["dur"] * FPS)
    for fi in range(n):
        t = fi / FPS
        img = Image.new("RGBA", (W, H), BG + (255,))
        dots_bg(img, t)
        d = ImageDraw.Draw(img)
        sc = ease_out_back(t / 0.7) * (1 + 0.03 * math.sin(t * 4))
        text_scaled(img, (W / 2, 220), "Find the", 96, sc, (255, 255, 255), 10, DARKT)
        text_scaled(img, (W / 2, 330), "Different One!", 104, sc, YELLOW, 10, DARKT)

        rd_i = None
        for i, rd in enumerate(tl["rounds"]):
            if rd["s"] <= t < rd["e"]:
                rd_i = i

        if t < tl["intro_end"]:
            for k, (x, y) in enumerate(CELLS):
                p = ease_out_back((t - 0.3 - k * 0.12) / 0.5)
                if p > 0.02:
                    text_scaled(img, (x, y - 150), "?", 260, p * (1 + 0.05 * math.sin(t * 5 + k)), YELLOW, 10, DARKT)
            text_scaled(img, (W / 2, 1420), "Part 2!", 80, ease_out_back((t - 0.6) / 0.6), (255, 255, 255), 8, DARKT)

        elif rd_i is not None:
            rd = tl["rounds"][rd_i]
            same, odd, pos, answer = ROUNDS[rd_i]
            text_scaled(img, (W / 2, 450), f"Round {rd_i + 1} of 3", 56, 1, (255, 255, 255), 5, DARKT)
            bp = ease_out_back((t - rd["s"]) / 0.4)
            d.rounded_rectangle((W / 2 - 440 * bp, 920 - 420 * bp, W / 2 + 440 * bp, 920 + 420 * bp),
                                int(60 * bp) or 1, fill=(255, 255, 255), outline=YELLOW, width=14)
            revealed = t >= rd["reveal"]
            for k, (x, y) in enumerate(CELLS):
                kind = odd if k == pos else same
                p = ease_out_back((t - rd["s"] - k * 0.1) / 0.45)
                if p <= 0.02:
                    continue
                blink = ((t + k * 0.7) % 3.0) < 0.12
                h = abs(math.sin(t * 3 + k)) * 12
                s = p
                m = 0
                if revealed and k == pos:
                    kk = t - rd["reveal"]
                    h = abs(math.sin(kk * 8)) * 40 * math.exp(-kk * 1.5)
                    s = 1 + 0.12 * math.exp(-kk * 3)
                    m = mouths[fi]
                sp = spr[kind][(blink, m)]
                if revealed and k != pos:
                    sp = sp.copy()
                    sp.putalpha(sp.split()[3].point(lambda a: a * 0.35))
                paste_squash(img, sp, x, y - h, s, s)
            if revealed:
                kk = t - rd["reveal"]
                rp = ease_out_back(kk / 0.4)
                x, y = CELLS[pos]
                d = ImageDraw.Draw(img)
                r = 175 * rp
                d.ellipse((x - r, y - 150 - r, x + r, y - 150 + r), outline=(40, 200, 90), width=16)
                if kk < 1.4:
                    for a, dist, sr, col in SPARKS:
                        dd = dist * 0.55 * min(1, kk * 3)
                        star_shape(d, x + dd * math.cos(a), y - 150 + dd * math.sin(a), sr * 0.8 * (1 - kk / 1.4), col)
                text_scaled(img, (W / 2, 1460), answer, 96, rp, YELLOW, 10, DARKT)
            elif t >= rd["q"]:
                k = min(2, int((t - rd["q"]) / 0.8))
                kp = ease_out_back(((t - rd["q"]) - k * 0.8) / 0.35)
                text_scaled(img, (W / 2, 1460), str(3 - k), 200, kp, YELLOW, 12, DARKT)
            else:
                text_scaled(img, (W / 2, 1460), "Which one?", 90, ease_out_back((t - rd["s"] - 0.4) / 0.5), (255, 255, 255), 8, DARKT)
        else:
            k = t - tl["end"]
            text_scaled(img, (W / 2, 640), "Did you find", 90, ease_out_back(k / 0.5), (255, 255, 255), 8, DARKT)
            text_scaled(img, (W / 2, 750), "them all?", 90, ease_out_back(k / 0.5), (255, 255, 255), 8, DARKT)
            for i, kind in enumerate([r[1] for r in ROUNDS]):
                p = ease_out_back((k - i * 0.15) / 0.5)
                if p > 0.02:
                    h = abs(math.sin(t * 6 + i)) * 40
                    paste_squash(img, spr[kind][(False, 2 if (t * 4 + i) % 2 < 1 else 0)], 220 + 320 * i, 1130 - h, 0.8 * p, 0.8 * p)
            s = ease_out_back((k - 1.2) / 0.5) * (1 + 0.04 * math.sin(t * 6))
            if s > 0.02:
                d = ImageDraw.Draw(img)
                pw, ph = 500 * s, 140 * s
                d.rounded_rectangle((W / 2 - pw / 2, 1330 - ph / 2, W / 2 + pw / 2, 1330 + ph / 2),
                                    int(70 * s) or 1, fill=(230, 30, 40))
                text_scaled(img, (W / 2, 1330), "SUBSCRIBE", 80, s, (255, 255, 255), 0, (255, 255, 255))

        fade = min(1.0, t / 0.3, (tl["dur"] - t) / 0.7)
        if fade < 1:
            img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0.0, fade))
        vw.write(img)
        rs = tl["rounds"]
        for name, tt in (("intro", 1.5), ("puzzle", rs[0]["q"] + 0.3), ("reveal", rs[1]["reveal"] + 0.6),
                         ("end", tl["end"] + 2.5)):
            if fi == int(tt * FPS):
                img.save(f"build/v10_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
