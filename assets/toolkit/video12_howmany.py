"""Video 12 (Short, 9:16): How Many? Counting quiz, 3 rounds.
Run: .\\voice_lines.ps1 -Name howmany   then   python video12_howmany.py"""
import math

import numpy as np
from PIL import Image, ImageDraw

from fruitkit import (FPS, SR, VideoWriter, add, chime, ease_out_back, load_voice, midi_hz,
                      mouth_levels, music_bed, paste_squash, pluck, pop, sprite_set,
                      text_scaled, write_wav)
from video4_guess import SPARKS, star_shape

W, H = 1080, 1920
OUT = "output/12_How_Many_Counting_Quiz_Short.mp4"
ROUNDS = [("strawberry", 3, "Three strawberries!"),
          ("blueberry", 5, "Five blueberries!"),
          ("banana", 4, "Four bananas!")]
SPOTS = {  # centre-bottom of each fruit inside the board
    3: [(540, 800), (380, 1210), (700, 1210)],
    4: [(370, 800), (710, 800), (370, 1210), (710, 1210)],
    5: [(360, 800), (720, 800), (260, 1210), (540, 1210), (820, 1210)],
}
BG = (125, 85, 215)
DOTS = (145, 110, 230)
DARKT = (55, 30, 110)
YELLOW = (255, 214, 50)
BADGE = 0.22  # seconds between counting badges at reveal


def build():
    clips = {i: load_voice("howmany", i) for i in range(8)}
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
        say = reveal + ROUNDS[r][1] * BADGE + 0.2
        ev.append((say, 2 + 2 * r))
        e = say + L[2 + 2 * r] + 1.0
        rounds.append(dict(s=R, q=q, reveal=reveal, say=say, e=e))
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
    for r, rd in enumerate(tl["rounds"]):
        cnt = ROUNDS[r][1]
        for k in range(cnt):
            add(sfx, pop(0.15, 0.35), rd["s"] + k * 0.1)
        for k in range(3):
            add(sfx, pluck(midi_hz(84 + k * 2), 0.3, 0.5), rd["q"] + k * 0.8)
        for k in range(cnt):
            add(sfx, pluck(midi_hz(72 + 2 * k), 0.2, 0.4), rd["reveal"] + k * BADGE)
        add(sfx, chime(0.4), rd["say"])
    add(sfx, chime(), tl["end"])
    prog = [([57, 60, 64], 45), ([60, 64, 67], 48), ([55, 59, 62], 43), ([53, 57, 60], 41)]
    music = music_bed(tl["dur"], bpm=116, prog=prog)[:n]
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
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=DOTS)


def main():
    clips, ev, tl = build()
    voice = build_audio(clips, ev, tl, "build/howmany.wav")
    mouths = mouth_levels(voice, tl["dur"])
    spr = {k: sprite_set(k, 250) for k, _, _ in ROUNDS}

    vw = VideoWriter(OUT, W, H, "build/howmany.wav")
    n = int(tl["dur"] * FPS)
    for fi in range(n):
        t = fi / FPS
        img = Image.new("RGBA", (W, H), BG + (255,))
        dots_bg(img, t)
        d = ImageDraw.Draw(img)
        sc = ease_out_back(t / 0.7) * (1 + 0.03 * math.sin(t * 4))
        text_scaled(img, (W / 2, 220), "How Many?", 120, sc, YELLOW, 12, DARKT)
        text_scaled(img, (W / 2, 330), "Can you count?", 80, sc, (255, 255, 255), 8, DARKT)

        rd_i = None
        for i, rd in enumerate(tl["rounds"]):
            if rd["s"] <= t < rd["e"]:
                rd_i = i

        if t < tl["intro_end"]:
            for k, (x, y) in enumerate(SPOTS[4]):
                p = ease_out_back((t - 0.3 - k * 0.12) / 0.5)
                if p > 0.02:
                    text_scaled(img, (x, y - 150), str(k + 1), 230, p * (1 + 0.05 * math.sin(t * 5 + k)), YELLOW, 10, DARKT)

        elif rd_i is not None:
            rd = tl["rounds"][rd_i]
            fruit, cnt, answer = ROUNDS[rd_i]
            text_scaled(img, (W / 2, 450), f"Round {rd_i + 1} of 3", 56, 1, (255, 255, 255), 5, DARKT)
            bp = ease_out_back((t - rd["s"]) / 0.4)
            d.rounded_rectangle((W / 2 - 450 * bp, 930 - 430 * bp, W / 2 + 450 * bp, 930 + 430 * bp),
                                int(60 * bp) or 1, fill=(255, 255, 255), outline=YELLOW, width=14)
            for k, (x, y) in enumerate(SPOTS[cnt]):
                p = ease_out_back((t - rd["s"] - k * 0.1) / 0.45)
                if p <= 0.02:
                    continue
                blink = ((t + k * 0.7) % 3.0) < 0.12
                h = abs(math.sin(t * 3 + k)) * 12
                m = 0
                bt = rd["reveal"] + k * BADGE
                if t >= bt:
                    kk = t - bt
                    h = abs(math.sin(kk * 8)) * 45 * math.exp(-kk * 2)
                    m = mouths[fi] if t >= rd["say"] else 2
                paste_squash(img, spr[fruit][(blink, m)], x, y - h, p, p)
                if t >= bt:
                    bpp = ease_out_back((t - bt) / 0.3)
                    bx, by = x + 95, y - 250
                    rr = 38 * bpp
                    d = ImageDraw.Draw(img)
                    d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=YELLOW, outline=DARKT, width=5)
                    text_scaled(img, (bx, by), str(k + 1), 52, bpp, DARKT, 0, DARKT)
            if t >= rd["reveal"]:
                if t >= rd["say"]:
                    kk = t - rd["say"]
                    rp = ease_out_back(kk / 0.4)
                    text_scaled(img, (W / 2, 1460), answer, 92, rp, YELLOW, 10, DARKT)
                    if kk < 1.4:
                        d = ImageDraw.Draw(img)
                        for a, dist, sr, col in SPARKS:
                            dd = dist * min(1, kk * 3)
                            star_shape(d, W / 2 + dd * math.cos(a), 930 + dd * 0.9 * math.sin(a), sr * 0.8 * (1 - kk / 1.4), col)
                else:
                    text_scaled(img, (W / 2, 1460), "Let's count!", 90, 1, (255, 255, 255), 8, DARKT)
            elif t >= rd["q"]:
                k = min(2, int((t - rd["q"]) / 0.8))
                kp = ease_out_back(((t - rd["q"]) - k * 0.8) / 0.35)
                d = ImageDraw.Draw(img)
                for j in range(3 - k):  # timer dots shrink 3 -> 1 (no digits, so kids aren't misled)
                    cx = W / 2 + (j - (2 - k) / 2) * 110
                    r = 34 * (kp if j == 2 - k else 1)
                    d.ellipse((cx - r, 1460 - r, cx + r, 1460 + r), fill=YELLOW, outline=DARKT, width=8)
                text_scaled(img, (W / 2, 1580), "Count them!", 64, 1, (255, 255, 255), 6, DARKT)
            else:
                text_scaled(img, (W / 2, 1460), "How many?", 90, ease_out_back((t - rd["s"] - 0.4) / 0.5), (255, 255, 255), 8, DARKT)
        else:
            k = t - tl["end"]
            text_scaled(img, (W / 2, 640), "Did you count", 90, ease_out_back(k / 0.5), (255, 255, 255), 8, DARKT)
            text_scaled(img, (W / 2, 750), "them all?", 90, ease_out_back(k / 0.5), (255, 255, 255), 8, DARKT)
            for i, (kind, _, _) in enumerate(ROUNDS):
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
        for name, tt in (("intro", 1.5), ("puzzle", rs[0]["q"] + 0.3), ("count", rs[1]["reveal"] + 0.7),
                         ("answer", rs[2]["say"] + 0.5), ("end", tl["end"] + 2.5)):
            if fi == int(tt * FPS):
                img.save(f"build/v12_{name}.png")
    vw.close()
    print("wrote", OUT, f"{tl['dur']:.1f}s")


if __name__ == "__main__":
    main()
