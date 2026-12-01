import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess
from render import *

NIGHT = (34, 40, 66)
P = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["wave", "hide", "laugh", "shock", "point", "sleep"]}

def bubble(text, light=True, w=None):
    f = font("Black", 76)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=f)[2]
    w = w or tw + 110; h = 170
    im = Image.new("RGBA", (w, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bg = WHITE if light else (62, 72, 110)
    d.rounded_rectangle((0, 0, w, h), 60, fill=bg)
    d.polygon([(w * 0.42, h - 4), (w * 0.56, h - 4), (w * 0.47, h + 66)], fill=bg)
    d.text((w / 2, h / 2), text, font=f, fill=DARK if light else CREAM, anchor="mm")
    return im

def coffee(n, light):
    im = bubble(" ", light=light, w=600); d = ImageDraw.Draw(im)
    d.text((60, 85), f"Кофе №{n}", font=font("Black", 76), fill=DARK if light else CREAM, anchor="lm")
    cup(d, 455, 60, 0.95, NAVY if light else SAND)
    return im

def cup(d, x, y, s, col):
    d.rounded_rectangle((x, y, x + 70 * s, y + 80 * s), 14 * s, fill=col)
    d.arc((x + 50 * s, y + 15 * s, x + 100 * s, y + 60 * s), 270, 90, fill=col, width=int(12 * s))
    for k in range(3):
        xx = x + 14 * s + k * 20 * s
        d.arc((xx, y - 45 * s, xx + 16 * s, y - 5 * s), 200, 340, fill=col, width=int(5 * s))

def header(d, morning, cx=W / 2, size=150):
    if morning:
        d.text((cx, 290), "8:00", font=font("Black", size), fill=DARK, anchor="mm")
    else:
        d.text((cx, 290), "20:00", font=font("Black", size), fill=CREAM, anchor="mm")

def scene(kind, u):
    morning = kind in ("wave", "laugh")
    img = Image.new("RGBA", (W, H), (YEL if morning else NIGHT) + (255,)); d = ImageDraw.Draw(img)
    header(d, morning)
    by = 1640
    if kind == "wave":
        alive(u, 0.0, 0.55, W / 2, by, img, src=P["wave"], jump=300)
        b = ease_back((u - 0.25) / 0.25)
        if b > 0: paste_scaled(img, bubble("Отличный вопрос!"), W / 2, 760, b)
    elif kind == "hide":
        sh = 6 * math.sin(u * 38)
        k = ease_back(u / 0.25)
        paste_sq(img, P["hide"], W / 2 + sh, by, 0.55 * k, 1, 1, 0)
        b = ease_back((u - 0.25) / 0.25)
        if b > 0: paste_scaled(img, bubble("…ещё раз. Медленно.", light=False), W / 2, 760, b)
    elif kind == "laugh":
        alive(u, 0.0, 0.55, W / 2, by, img, src=P["laugh"], jump=300)
        b = ease_back((u - 0.2) / 0.25)
        if b > 0:
            paste_scaled(img, coffee(1, True), W / 2, 760, b)
    elif kind == "shock":
        k = ease_back(u / 0.2)
        paste_sq(img, P["shock"], W / 2, by, 0.55 * k, 1, 1, 0)
        n = 2 + min(3, int(max(0, u - 0.15) / 0.17))
        bb = coffee(n, False)
        jolt = 1 + 0.08 * max(0, 1 - ((u - 0.15) % 0.17) / 0.1) if u < 0.75 else 1
        paste_scaled(img, bb, W / 2, 760, ease_back(u / 0.2) * jolt)
    return img

def final(u):
    img = Image.new("RGBA", (W, H), YEL + (255,)); d = ImageDraw.Draw(img)
    split = W / 2 + (W / 2) * (1 - ease_out(u / 0.3))
    d.rectangle((split, 0, W, H), fill=NIGHT)
    header(d, True, W / 4, 120); header(d, False, W * 0.75, 120)
    alive(u, 0.1, 0.36, W / 4, 1680, img, src=P["point"], jump=0)
    s = ease_back((u - 0.2) / 0.3)
    if s > 0:
        br = 0.02 * math.sin(u * 2.5)
        paste_sq(img, P["sleep"], W * 0.75, 1680, 0.4 * s, 1 + br, 1 - br, 0)
        for k in range(3):
            ph = (u * 0.8 + k / 3) % 1; a = math.sin(ph * math.pi)
            col = tuple(int(CREAM[c] * a + NIGHT[c] * (1 - a)) for c in range(3))
            d.text((W * 0.75 + 130 + k * 30, 1330 - ph * 110 - k * 30), "z", font=font("Black", 40 + k * 10), fill=col)
    c = ease_back((u - 0.5) / 0.3)
    if c > 0:
        pill = Image.new("RGBA", (900, 150), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle((0, 0, 900, 150), 75, fill=WHITE)
        pd.text((450, 75), "Вы сейчас какой?", font=font("Black", 70), fill=DARK, anchor="mm")
        paste_scaled(img, pill, W / 2, 760, c)
    return img

# timeline: (start, end, kind)
TL = [(0.0, 1.4, "wave"), (1.4, 2.9, "hide"), (2.9, 4.0, "laugh"), (4.0, 5.3, "shock")]
FINAL_T = 5.3
WHIP = 0.18

def frame(i, n):
    t = i / FPS
    if t >= FINAL_T + WHIP:
        return final(t - FINAL_T - WHIP)
    for k, (a, b, kind) in enumerate(TL):
        if a <= t < b:
            u = t - a
            cur = scene(kind, u)
            if k > 0 and u < WHIP:     # whip in from the right, previous slides out left
                prev_kind = TL[k - 1][2]
                prev = scene(prev_kind, TL[k - 1][1] - TL[k - 1][0])
                p = ease_out(u / WHIP); off = int(W * p)
                out = Image.new("RGBA", (W, H)); out.paste(prev, (-off, 0)); out.paste(cur, (W - off, 0))
                return out
            return cur
    # whip into final
    u = t - FINAL_T; p = ease_out(u / WHIP); off = int(W * p)
    prev = scene("shock", TL[-1][1] - TL[-1][0]); cur = final(0)
    out = Image.new("RGBA", (W, H)); out.paste(prev, (-off, 0)); out.paste(cur, (W - off, 0))
    return out

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        ts = [0.8, 1.48, 2.3, 3.5, 4.8, 8.0]
        s = Image.new("RGB", (6 * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save("sk_prev.png")
    else:
        render("sk", frame, 9.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "sk.mp4", "-c", "copy", "-movflags", "+faststart",
                        "cheddar_reel_04_8vs20_sketch.mp4"], check=True)
