import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess, random
from render import *

P = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["think", "shock", "celebrate"]}
RED = (214, 72, 60); GREEN = (46, 150, 80); GRID = (205, 222, 240)
NX0, NX1, NY0, NY1 = 90, 990, 520, 1240

ATT = [(0.3, "x = 15", False), (1.4, "x = 8,3", False), (2.4, "x = 5", True)]
COUNT = [(0.0, 1), (0.9, 2), (1.8, 7)]
WIN_T = 2.4

def notebook(img, d, t):
    d.rounded_rectangle((NX0, NY0 + 10, NX1, NY1 + 10), 30, fill=(215, 205, 190))
    d.rounded_rectangle((NX0, NY0, NX1, NY1), 30, fill=WHITE)
    for x in range(NX0 + 40, NX1 - 20, 44): d.line((x, NY0 + 20, x, NY1 - 20), fill=GRID, width=2)
    for y in range(NY0 + 40, NY1 - 20, 44): d.line((NX0 + 20, y, NX1 - 20, y), fill=GRID, width=2)
    d.line((NX0 + 120, NY0 + 20, NX0 + 120, NY1 - 20), fill=(235, 150, 150), width=3)
    d.text((NX0 + 160, NY0 + 80), "3x + 5 = 20", font=font("Black", 84), fill=NAVY, anchor="lm")
    y = NY0 + 230
    for t0, txt, ok in ATT:
        if t < t0: break
        f = font("Black", 76 if ok else 64)
        full = d.textbbox((0, 0), txt, font=f)[2]
        p = clamp((t - t0) / 0.35)                      # handwriting reveal
        x0 = NX0 + 160
        tmp = Image.new("RGBA", (full + 20, 110), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((0, 55), txt, font=f, fill=GREEN if ok else DARK, anchor="lm")
        tmp = tmp.crop((0, 0, max(1, int((full + 20) * p)), 110))
        img.alpha_composite(tmp, (x0, int(y - 55)))
        if p >= 1:
            m = ease_back((t - t0 - 0.35) / 0.2)
            if m > 0:
                badge = Image.new("RGBA", (110, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(badge)
                bd.ellipse((0, 0, 110, 110), fill=GREEN if ok else RED)
                if ok: check(bd, 26, 30, 58, WHITE, 11)
                else:
                    bd.line((32, 32, 78, 78), fill=WHITE, width=12); bd.line((78, 32, 32, 78), fill=WHITE, width=12)
                paste_scaled(img, badge, x0 + full + 90, y, m)
            if not ok:
                d.line((x0 - 10, y, x0 + full + 10, y), fill=RED, width=7)
        y += 150

random.seed(4)
CONF = [(random.uniform(60, 1020), random.uniform(-300, 0), random.uniform(-200, 200), random.uniform(500, 900),
         random.choice([YEL, RED, (60, 130, 230), GREEN, PINK]), random.uniform(0, 6.28)) for _ in range(70)]

def frame(i, n):
    t = i / FPS
    win = t >= WIN_T + 0.55
    img = Image.new("RGBA", (W, H), (YEL if win else CREAM) + (255,)); d = ImageDraw.Draw(img)
    if not win:
        text_c(d, 190, "Репетиторы, знакомо?", font("Black", 78), DARK)
        cnt = [c for t0, c in COUNT if t >= t0][-1]
        t0 = [t0 for t0, c in COUNT if t >= t0][-1]
        k = 1.0 if t0 == 0 else ease_back((t - t0) / 0.2)
        lab = Image.new("RGBA", (900, 110), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((450, 55), f"Объясняю в {cnt}-й раз", font=font("Bold", 62), fill=RED if cnt == 7 else NAVY, anchor="mm")
        paste_scaled(img, lab, W / 2, 330, k)
        notebook(img, d, t)
        if t > 0.9:
            sh = 3 * math.sin(t * 40) if t > 1.8 else 0
            alive(t, 0.9, 0.27, 860 + sh, 1700, img, src=P["think"] if t < 1.8 else P["shock"], jump=300 if t < 1.8 else 0)
    else:
        u = t - WIN_T - 0.55
        hd = Image.new("RGBA", (1000, 160), (0, 0, 0, 0))
        ImageDraw.Draw(hd).text((500, 80), "ПОЛУЧИЛОСЬ!", font=font("Black", 112), fill=DARK, anchor="mm")
        paste_scaled(img, hd, W / 2, 300, ease_back(u / 0.25))
        alive(u, 0.0, 0.62, W / 2, 1560, img, src=P["celebrate"], jump=600)
        for (x, y0, vx, vy, col, ph) in CONF:
            x1 = x + vx * u; y1 = y0 + vy * u + 300 * u * u
            if y1 < H:
                a = ph + u * 6
                w2, h2 = 18 * abs(math.cos(a)) + 4, 30
                d.rectangle((x1 - w2 / 2, y1 - h2 / 2, x1 + w2 / 2, y1 + h2 / 2), fill=col)
        c = ease_back((u - 1.0) / 0.3)
        if c > 0:
            pill = Image.new("RGBA", (920, 150), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle((0, 0, 920, 150), 75, fill=WHITE)
            pd.text((460, 75), "Лайк, если узнали себя", font=font("Black", 64), fill=DARK, anchor="mm")
            paste_scaled(img, pill, W / 2, 470, c)
    # flash on the win
    if WIN_T + 0.4 <= t < WIN_T + 0.55:
        img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), WHITE), 0.6).convert("RGBA")
    return img

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        ts = [0.0, 1.3, 2.3, 2.9, 3.6, 7.0]
        s = Image.new("RGB", (6 * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save("un_prev.png")
    else:
        render("un", frame, 8.5)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "un.mp4", "-c", "copy", "-movflags", "+faststart",
                        "cheddar_reel_06_understood.mp4"], check=True)
