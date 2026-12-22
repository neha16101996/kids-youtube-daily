"""Christmas characters in the Fruit Babies style. Kinds: tree, star, bell, gift, snowman, candy,
and any fruit with a Santa hat, e.g. "apple+hat"."""
import math

from PIL import Image, ImageDraw

from fruitkit import _face, _leaf, make_char

RED, GREEN, GOLD = (225, 45, 60), (45, 155, 80), (255, 205, 60)


def _hat(img, cx, y, w):
    """Santa hat whose brim is centred at (cx, y)."""
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 0.42 * w, y), (cx + 0.42 * w, y), (cx + 0.30 * w, y - 0.42 * w),
               (cx + 0.62 * w, y - 0.30 * w), (cx + 0.10 * w, y - 0.72 * w)], fill=RED)
    d.rounded_rectangle((cx - 0.5 * w, y - 0.10 * w, cx + 0.5 * w, y + 0.12 * w), int(0.11 * w),
                        fill=(255, 255, 255), outline=(215, 225, 240), width=3)
    r = 0.12 * w
    px, py = cx + 0.62 * w, y - 0.28 * w
    d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255), outline=(215, 225, 240), width=3)


def make_xmas(kind, size, blink=False, mouth=0):
    if kind == "star":
        return make_char("star", size, blink, mouth)
    W = size * 2
    if kind.endswith("+hat"):
        img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        s = int(W * 0.82)
        fruit = make_char(kind[:-4], s, blink, mouth)
        img.alpha_composite(fruit, ((W - s) // 2, W - s))
        top = {"banana+hat": 0.60, "pear+hat": 0.40, "strawberry+hat": 0.40}.get(kind, 0.38)
        _hat(img, 0.5 * W, top * W, 0.44 * W)
        return img.resize((size, size), Image.LANCZOS)

    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "tree":
        d.rectangle((0.42 * W, 0.80 * W, 0.58 * W, 0.97 * W), fill=(125, 80, 45))
        for top, bot, hw, col in ((0.44, 0.86, 0.42, (35, 135, 70)), (0.27, 0.64, 0.33, (45, 155, 80)),
                                  (0.12, 0.42, 0.23, (60, 175, 95))):
            d.polygon([(0.5 * W, top * W), ((0.5 - hw) * W, bot * W), ((0.5 + hw) * W, bot * W)], fill=col)
        for x, y, c in ((0.44, 0.35, RED), (0.57, 0.38, GOLD), (0.27, 0.59, GOLD), (0.73, 0.59, RED),
                        (0.18, 0.81, RED), (0.36, 0.82, (90, 160, 245)), (0.64, 0.82, GOLD), (0.82, 0.81, (90, 160, 245))):
            r = 0.028 * W
            d.ellipse((x * W - r, y * W - r, x * W + r, y * W + r), fill=c)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = (0.10 if i % 2 == 0 else 0.045) * W
            pts.append((0.5 * W + r * math.cos(a), 0.12 * W + r * math.sin(a)))
        d.polygon(pts, fill=GOLD)
        _face(d, 0.5 * W, 0.62 * W, 0.34 * W, blink, mouth)
    elif kind == "bell":
        d.ellipse((0.41 * W, 0.80 * W, 0.59 * W, 0.97 * W), fill=(205, 145, 30))
        d.ellipse((0.22 * W, 0.18 * W, 0.78 * W, 0.80 * W), fill=GOLD)
        d.polygon([(0.22 * W, 0.48 * W), (0.78 * W, 0.48 * W), (0.90 * W, 0.80 * W), (0.10 * W, 0.80 * W)], fill=GOLD)
        d.rounded_rectangle((0.07 * W, 0.76 * W, 0.93 * W, 0.87 * W), int(0.055 * W), fill=(240, 180, 40))
        d.ellipse((0.29 * W, 0.28 * W, 0.38 * W, 0.44 * W), fill=(255, 235, 150))
        _leaf(d, 0.36 * W, 0.15 * W, 0.28 * W, 0.16 * W, 20, GREEN)
        _leaf(d, 0.64 * W, 0.15 * W, 0.28 * W, 0.16 * W, -20, GREEN)
        r = 0.055 * W
        d.ellipse((0.5 * W - r, 0.17 * W - r, 0.5 * W + r, 0.17 * W + r), fill=RED)
        _face(d, 0.5 * W, 0.56 * W, 0.38 * W, blink, mouth)
    elif kind == "gift":
        d.rounded_rectangle((0.14 * W, 0.40 * W, 0.86 * W, 0.96 * W), int(0.04 * W), fill=(60, 130, 225))
        d.rectangle((0.44 * W, 0.40 * W, 0.56 * W, 0.96 * W), fill=GOLD)
        d.rounded_rectangle((0.09 * W, 0.28 * W, 0.91 * W, 0.44 * W), int(0.03 * W), fill=(85, 155, 245))
        d.rectangle((0.44 * W, 0.28 * W, 0.56 * W, 0.44 * W), fill=GOLD)
        for sx in (-1, 1):
            x = 0.5 * W + sx * 0.15 * W
            d.ellipse((x - 0.15 * W, 0.08 * W, x + 0.15 * W, 0.29 * W), fill=GOLD)
            d.ellipse((x - 0.075 * W, 0.135 * W, x + 0.075 * W, 0.235 * W), fill=(225, 160, 30))
        d.ellipse((0.43 * W, 0.15 * W, 0.57 * W, 0.30 * W), fill=(240, 180, 40))
        d.ellipse((0.23 * W, 0.47 * W, 0.77 * W, 0.93 * W), fill=(120, 180, 250))
        _face(d, 0.5 * W, 0.67 * W, 0.36 * W, blink, mouth)
    elif kind == "snowman":
        body, line = (238, 247, 255), (120, 170, 220)
        lw = int(0.012 * W)
        for sx in (-1, 1):
            d.line((0.5 * W + sx * 0.24 * W, 0.70 * W, 0.5 * W + sx * 0.44 * W, 0.56 * W), fill=(120, 80, 45), width=int(0.03 * W))
        d.ellipse((0.19 * W, 0.50 * W, 0.81 * W, 0.97 * W), fill=body, outline=line, width=lw)
        d.ellipse((0.25 * W, 0.16 * W, 0.75 * W, 0.62 * W), fill=body, outline=line, width=lw)
        d.rounded_rectangle((0.29 * W, 0.565 * W, 0.71 * W, 0.645 * W), int(0.04 * W), fill=RED)
        d.rounded_rectangle((0.58 * W, 0.60 * W, 0.67 * W, 0.80 * W), int(0.03 * W), fill=RED)
        for y in (0.74, 0.85):
            r = 0.022 * W
            d.ellipse((0.47 * W - r, y * W - r, 0.47 * W + r, y * W + r), fill=(50, 45, 60))
        d.rectangle((0.35 * W, 0.03 * W, 0.65 * W, 0.19 * W), fill=(55, 50, 75))
        d.rectangle((0.35 * W, 0.14 * W, 0.65 * W, 0.19 * W), fill=RED)
        d.rounded_rectangle((0.26 * W, 0.18 * W, 0.74 * W, 0.225 * W), int(0.02 * W), fill=(55, 50, 75))
        _face(d, 0.5 * W, 0.38 * W, 0.34 * W, blink, mouth)
        d.polygon([(0.485 * W, 0.40 * W), (0.485 * W, 0.44 * W), (0.555 * W, 0.425 * W)], fill=(255, 140, 40))
    elif kind == "candy":
        mask = Image.new("L", (W, W), 0)
        m = ImageDraw.Draw(mask)
        r = 0.095 * W
        path = [(0.62 * W, y / 100 * W) for y in range(87, 30, -1)]
        path += [(0.44 * W + 0.18 * W * math.cos(math.radians(a)), 0.30 * W - 0.18 * W * math.sin(math.radians(a)))
                 for a in range(0, 181, 3)]
        path += [(0.26 * W, y / 100 * W) for y in range(30, 41)]
        for x, y in path:
            m.ellipse((x - r, y - r, x + r, y + r), fill=255)
        stripes = Image.new("RGBA", (W, W), (255, 250, 250, 255))
        sd = ImageDraw.Draw(stripes)
        step = 0.17 * W
        for i in range(-8, 16):
            y = i * step
            sd.polygon([(0, y), (W, y - 0.6 * W), (W, y - 0.6 * W + step / 2), (0, y + step / 2)], fill=RED)
        img.paste(stripes, (0, 0), mask)
        d = ImageDraw.Draw(img)
        d.ellipse((0.40 * W, 0.44 * W, 0.84 * W, 0.84 * W), fill=(255, 245, 240), outline=RED, width=int(0.018 * W))
        _face(d, 0.62 * W, 0.62 * W, 0.30 * W, blink, mouth)
    else:
        raise ValueError(kind)
    return img.resize((size, size), Image.LANCZOS)


def xmas_set(kind, size):
    return {(b, m): make_xmas(kind, size, b, m) for b in (False, True) for m in (0, 1, 2)}


if __name__ == "__main__":
    kinds = ["tree", "star", "bell", "gift", "snowman", "candy"] + [
        f + "+hat" for f in ("apple", "orange", "banana", "strawberry", "pear", "grapes")]
    sheet = Image.new("RGBA", (6 * 300, 600), (225, 240, 252, 255))
    for i, k in enumerate(kinds):
        sheet.alpha_composite(make_xmas(k, 280, False, i % 3), ((i % 6) * 300 + 10, (i // 6) * 300 + 10))
    sheet.save("build/xmas_chars.png")
