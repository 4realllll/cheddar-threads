import math, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
YEL = (254, 193, 59); CREAM = (254, 250, 242); SAND = (253, 207, 137)
DARK = (39, 31, 31); NAVY = (44, 58, 94); PINK = (244, 167, 157); WHITE = (255, 255, 255)
import os
BASE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(BASE, "fonts") + "/"
def font(w, s): return ImageFont.truetype(F + f"InterDisplay-{w}.otf", s)

MASCOT = Image.open(os.path.join(BASE, "mascot.webp")).convert("RGBA")
MASCOT = MASCOT.resize((820, int(820 * MASCOT.height / MASCOT.width)), Image.LANCZOS)

def clamp(x): return max(0.0, min(1.0, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_back(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def text_c(d, y, s, f, fill, spacing=18, alpha=1.0, base=None):
    """centered multi-line text; returns bottom y"""
    lines = s.split("\n")
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        w = bb[2] - bb[0]; h = f.size
        col = fill if alpha >= 1 else tuple(int(fill[i] * alpha + base[i] * (1 - alpha)) for i in range(3))
        d.text(((W - w) / 2 - bb[0], y), ln, font=f, fill=col)
        y += h + spacing
    return y

def paste_scaled(img, src, cx, cy, scale, rot=0):
    if scale <= 0.01: return
    s = src.resize((max(1, int(src.width * scale)), max(1, int(src.height * scale))), Image.BILINEAR)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def note(text, bg, fg, f, pad=34):
    lines = text.split("\n")
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = max(tmp.textbbox((0, 0), l, font=f)[2] for l in lines) + pad * 2
    h = len(lines) * (f.size + 14) - 14 + pad * 2
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), 26, fill=(0, 0, 0, 90))
    d.rounded_rectangle((10, 10, w + 10, h + 10), 26, fill=bg)
    y = 10 + pad
    for l in lines:
        d.text((10 + pad, y), l, font=f, fill=fg); y += f.size + 14
    return im

# ---------- scenes ----------
def scene1(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), DARK + (255,)); d = ImageDraw.Draw(img)
    a = ease_out(t / 0.3)
    text_c(d, 470, "POV:", font("Bold", 64), YEL, alpha=a, base=DARK)
    # clock with blinking colon
    clock = "23:40" if int(t * 2) % 2 == 0 else "23 40"
    sc = 0.85 + 0.15 * ease_back(t / 0.45)
    cf = font("Black", int(250 * sc))
    text_c(d, 600 + (1 - sc) * 120, clock, cf, CREAM)
    b = ease_out((t - 0.5) / 0.4)
    text_c(d, 960 + 30 * (1 - b), "вы пытаетесь вспомнить,\nсколько занятий\nосталось у Пети",
           font("Bold", 74), CREAM, spacing=22, alpha=b, base=DARK)
    return img

NOTES = None
def scene2(i, n):
    global NOTES
    t = i / FPS
    f = font("SemiBold", 54)
    if NOTES is None:
        NOTES = [
            (note("Тетрадь:\n«оплатил 8? или 10?»", SAND + (255,), DARK, f), 330, 560, -5, 0.0),
            (note("Таблица:\nобновлена 3 недели назад", CREAM + (255,), DARK, f), 600, 830, 4, 0.45),
            (note("Мама Пети:\n«Мы же вроде платили?»", (220, 248, 198, 255), DARK, f), 420, 1110, -3, 0.9),
            (note("Заметки:\n«Петя перенос на чт???»", PINK + (255,), DARK, f), 640, 1390, 5, 1.35),
        ]
    shake = 6 * math.sin(t * 40) if t > 2.0 else 0
    img = Image.new("RGBA", (W, H), DARK + (255,))
    for im, x, y, r, t0 in NOTES:
        p = ease_back((t - t0) / 0.35)
        paste_scaled(img, im, x + shake, y, p, r)
    d = ImageDraw.Draw(img)
    a = ease_out((t - 2.0) / 0.3)
    if a > 0:
        text_c(d, 300, "…и где правда?", font("Black", 86), YEL, alpha=a, base=DARK)
    return img

def scene3(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), DARK + (255,)); d = ImageDraw.Draw(img)
    # yellow circle wipe from bottom center
    r = 2300 * ease_out(t / 0.45)
    d.ellipse((W / 2 - r, 1700 - r, W / 2 + r, 1700 + r), fill=YEL)
    p = ease_back((t - 0.25) / 0.55)
    cy = 1900 - (1900 - 1180) * p
    paste_scaled(img, MASCOT, W / 2, cy, 0.95)
    # speech bubble
    b = ease_back((t - 0.95) / 0.35)
    if b > 0:
        bub = Image.new("RGBA", (700, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
        bd.rounded_rectangle((0, 0, 700, 300), 60, fill=WHITE)
        bd.polygon([(420, 290), (520, 290), (470, 375)], fill=WHITE)
        bf = font("Black", 110)
        bd.text((350, 105), "Два.", font=bf, fill=DARK, anchor="mm")
        bd.text((350, 215), "Я записал.", font=font("Bold", 74), fill=NAVY, anchor="mm")
        paste_scaled(img, bub, W / 2 - 40, 520, b)
    return img

def check(d, x, y, s, col, w=10):
    d.line([(x, y + s * 0.5), (x + s * 0.38, y + s * 0.88), (x + s, y + s * 0.1)], fill=col, width=w, joint="curve")

def scene4(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    # card
    p = ease_out(t / 0.4)
    cx0, cy0 = 90, 560 + 60 * (1 - p)
    card = Image.new("RGBA", (900, 760), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 12, 900, 760), 48, fill=(0, 0, 0, 40))
    cd.rounded_rectangle((0, 0, 900, 748), 48, fill=WHITE, outline=SAND, width=4)
    cd.text((60, 60), "Петя С.", font=font("Black", 76), fill=DARK)
    cd.text((60, 160), "математика · абонемент на 8", font=font("Medium", 46), fill=(110, 95, 90))
    # 8 lesson dots, 6 done
    done = min(6, int(clamp((t - 0.3) / 0.9) * 6 + 0.001))
    for k in range(8):
        x = 60 + k * 100; y = 270
        if k < done:
            cd.ellipse((x, y, x + 76, y + 76), fill=NAVY); check(cd, x + 18, y + 20, 40, WHITE, 8)
        else:
            cd.ellipse((x, y, x + 76, y + 76), outline=NAVY, width=6)
    a = ease_back((t - 1.3) / 0.35)
    if a > 0:
        pill = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle((0, 0, 560, 120), 60, fill=YEL)
        pd.ellipse((36, 36, 84, 84), fill=(230, 140, 20))
        pd.text((110, 60), "Осталось 2", font=font("Black", 62), fill=DARK, anchor="lm")
        paste_scaled(card, pill, 60 + 280, 450, a)
    b = ease_out((t - 1.9) / 0.35)
    if b > 0:
        col = tuple(int(NAVY[k] * b + 255 * (1 - b)) for k in range(3))
        check(cd, 60, 590, 50, col, 9)
        cd.text((135, 615), "маме ушло напоминание", font=font("SemiBold", 52), fill=col, anchor="lm")
    img.alpha_composite(card, (int(cx0), int(cy0)))
    # mascot peeking bottom right
    m = ease_back((t - 2.2) / 0.5)
    if m > 0: paste_scaled(img, MASCOT, 870, 1440, 0.36 * m, 8)
    c = ease_out((t - 2.4) / 0.4)
    if c > 0:
        text_c(d, 290, "Чеддер считает.\nВы — учите.", font("Black", 84), DARK, spacing=16, alpha=c, base=CREAM)
    return img

SCENES = [("s1", scene1, 3.4), ("s2", scene2, 3.2), ("s3", scene3, 3.4), ("s4", scene4, 4.6)]

def render(name, fn, dur):
    n = int(round(dur * FPS))
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i, n).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for name, fn, dur in SCENES:
            for t in map(float, sys.argv[2:]):
                pass
        shots = [("s1", 1.6), ("s2", 2.6), ("s3", 2.0), ("s4", 3.8)]
        fns = dict((s[0], s[1]) for s in SCENES)
        tiles = [fns[s](int(t * FPS), 0).convert("RGB").resize((360, 640)) for s, t in shots]
        sheet = Image.new("RGB", (360 * 4 + 30, 640), (128, 128, 128))
        for k, tl in enumerate(tiles): sheet.paste(tl, (k * 370, 0))
        sheet.save("preview.png")
        fns["s4"](int(3.8 * FPS), 0).convert("RGB").save("full_s4.png")
    else:
        for s in SCENES: render(*s)
        with open("list.txt", "w") as f:
            for s in SCENES: f.write(f"file '{s[0]}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "list.txt",
                        "-c", "copy", "-movflags", "+faststart", "cheddar_reel_01.mp4"], check=True)

def bubble(big, small):
    bub = Image.new("RGBA", (700, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle((0, 0, 700, 300), 60, fill=WHITE)
    bd.polygon([(420, 290), (520, 290), (470, 375)], fill=WHITE)
    bd.text((350, 105), big, font=font("Black", 110), fill=DARK, anchor="mm")
    bd.text((350, 215), small, font=font("Bold", 56 if len(small) > 12 else 64), fill=NAVY, anchor="mm")
    return bub

def scene4b(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), YEL + (255,)); d = ImageDraw.Draw(img)
    # Cheddar stays where he was; the first bubble shrinks away
    paste_scaled(img, MASCOT, W / 2, 1180, 0.95)
    out = 1 - ease_out(t / 0.2)
    if out > 0: paste_scaled(img, bubble("Два.", "Я записал."), W / 2 - 40, 520, out)
    # mum's message
    m = ease_back((t - 0.25) / 0.35)
    if m > 0:
        msg = note("Мама Пети:\n«А разве не три?»", (220, 248, 198, 255), DARK, font("SemiBold", 58))
        paste_scaled(img, msg, W / 2, 400, m, -2)
    # Cheddar, deadpan
    b = ease_back((t - 1.5) / 0.3)
    if b > 0: paste_scaled(img, bubble("Два.", "Проверено. Сошлось."), W / 2 - 40, 720, b)
    return img


def paste_sq(img, src, cx, by, scale, sx=1.0, sy=1.0, rot=0):
    """paste anchored at bottom-centre (cx, by) with squash/stretch"""
    w = max(1, int(src.width * scale * sx)); h = max(1, int(src.height * scale * sy))
    s = src.resize((w, h), Image.BILINEAR)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(cx - s.width / 2), int(by - s.height)))

def alive(t, t0, scale, cx, by, img, src=None, jump=700):
    """Cheddar jumps in at t0, squashes on landing, then idles (breath + sway + small hops)"""
    src = src or MASCOT
    u = t - t0
    if u < 0: return
    if u < 0.35:                      # flying up from below
        k = ease_out(u / 0.35); dy = (1 - k) * jump; sx, sy = 0.9, 1.12
    elif u < 0.55:                    # squash on landing, then rebound
        k = (u - 0.35) / 0.2; dy = 0
        sq = math.sin(k * math.pi)
        sx, sy = 1 + 0.12 * sq, 1 - 0.12 * sq
    else:                             # idle
        v = u - 0.55
        dy = -abs(math.sin(v * 2.6)) * 22   # little hops
        br = 0.018 * math.sin(v * 5.2)
        sx, sy = 1 - br, 1 + br
        rot = 3.5 * math.sin(v * 2.6)
        paste_sq(img, src, cx, by + dy, scale, sx, sy, rot); return
    paste_sq(img, src, cx, by + dy, scale, sx, sy)
