import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess
from render import *

P = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["think", "laugh"]}

def chat():
    w = 920
    im = Image.new("RGBA", (w + 12, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, 220), 40, fill=(200, 190, 170))
    d.rounded_rectangle((0, 0, w, 210), 40, fill=(220, 248, 198))
    d.text((40, 28), "Мама Пети", font=font("Bold", 38), fill=(40, 120, 70))
    d.text((40, 82), "Подскажите, как вам удобнее:", font=font("SemiBold", 48), fill=DARK)
    d.text((40, 140), "сразу за месяц или за занятие?", font=font("SemiBold", 48), fill=DARK)
    return im
CHAT = chat()

def opt(n, title, accent=False):
    w = 900
    im = Image.new("RGBA", (w + 12, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, 150), 36, fill=(200, 145, 30) if accent else (200, 190, 170))
    d.rounded_rectangle((0, 0, w, 140), 36, fill=YEL if accent else WHITE)
    d.ellipse((28, 25, 118, 115), fill=NAVY)
    d.text((73, 72), str(n), font=font("Black", 52), fill=WHITE, anchor="mm")
    f = font("Black", 50)
    lines = title.split("\n")
    if len(lines) == 1:
        d.text((145, 70), title, font=f, fill=DARK, anchor="lm")
    else:
        d.text((145, 45), lines[0], font=f, fill=DARK, anchor="lm")
        d.text((145, 100), lines[1], font=font("Bold", 38), fill=NAVY, anchor="lm")
    return im
OPTS = [(0.5, opt(1, "Абонемент на месяц"), 0), (0.85, opt(2, "За каждое занятие"), 0), (1.2, opt(3, "Как удобно семье"), 0),
        (2.0, opt(4, "Авансом за год", True), -3)]
OPTS[3] = (2.0, opt(4, "Авансом за год\nмечтать не вредно", True), -3)

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    text_c(d, 150, "Репетиторы,\nкак вы берёте оплату?", font("Black", 70), DARK, spacing=8)
    buzz = 10 * math.sin(t * 80) * clamp(1 - t / 0.35)
    paste_scaled(img, CHAT, W / 2 + buzz, 445, 0.95 + 0.05 * ease_back(t / 0.2))
    y = 620
    for t0, im, rot in OPTS:
        s = ease_back((t - t0) / 0.25)
        if s > 0: paste_scaled(img, im, W / 2, y + 70, s, rot)
        y += 165
    c = ease_out((t - 2.8) / 0.3)
    if c > 0:
        col = tuple(int(NAVY[k] * c + CREAM[k] * (1 - c)) for k in range(3))
        d.text((W / 2, 1310), "Пишите цифру в комментариях", font=font("Black", 54), fill=col, anchor="mm")
    if 0.4 <= t < 2.0:
        alive(t, 0.4, 0.3, 840, 1760, img, src=P["think"], jump=300)
    elif t >= 2.0:
        alive(t, 2.0, 0.3, 840, 1760, img, src=P["laugh"], jump=0)
    return img

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        ts = [0.0, 1.5, 3.2, 6.0]
        s = Image.new("RGB", (4 * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save("pv_prev.png")
    else:
        render("pv", frame, 8.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pv.mp4", "-c", "copy", "-movflags", "+faststart",
                        "cheddar_reel_09_payvote.mp4"], check=True)
