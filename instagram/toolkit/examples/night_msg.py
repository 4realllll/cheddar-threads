import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess
from render import *

NIGHT = (30, 36, 60)
P = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["sleep", "shock", "think"]}

NOTES = [(0.25, "Мама Пети", "Добрый вечер! А можно завтра перенести?"),
         (1.2, "Мама Пети", "И на какое время можно?"),
         (1.9, "Мама Пети", "А то у нас бассейн до шести"),
         (2.5, "Мама Пети", "И Петя спрашивает, что задано")]
FINAL_T = 4.4

def notif(who, text):
    w, h = 900, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 36, fill=(235, 238, 245))
    d.rounded_rectangle((28, 30, 88, 90), 16, fill=(46, 160, 90))
    d.rectangle((40, 46, 76, 74), outline=WHITE, width=4); d.line((40, 46, 58, 62, 76, 46), fill=WHITE, width=4)
    d.text((110, 28), who, font=font("Bold", 36), fill=DARK)
    d.text((w - 30, 30), "сейчас", font=font("Medium", 30), fill=(120, 120, 130), anchor="ra")
    f = font("Medium", 38)
    t = text
    while d.textbbox((0, 0), t, font=f)[2] > w - 140: t = t[:-2] + "…"
    d.text((110, 82), t, font=f, fill=DARK)
    return im
NIMG = [notif(w, t) for _, w, t in NOTES]

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), NIGHT + (255,)); d = ImageDraw.Draw(img)
    # buzz shake when a notification lands
    buzz = 0
    for t0, *_ in NOTES:
        if 0 <= t - t0 < 0.3: buzz = 10 * math.sin((t - t0) * 90) * (1 - (t - t0) / 0.3)
    d.text((W / 2, 170), "Репетиторы, знакомо?", font=font("Black", 66), fill=YEL, anchor="mm")
    d.text((W / 2 + buzz, 360), "23:00", font=font("Black", 210), fill=WHITE, anchor="mm")
    d.text((W / 2 + buzz, 490), "понедельник, 16 ноября", font=font("Medium", 40), fill=(190, 196, 215), anchor="mm")
    # notifications: newest on top, older ones slide down
    dim = 1 - 0.72 * clamp((t - FINAL_T) / 0.3)
    shown = [k for k, (t0, *_) in enumerate(NOTES) if t >= t0]
    for pos, k in enumerate(reversed(shown)):
        t0 = NOTES[k][0]
        s = ease_back((t - t0) / 0.25)
        y = 650 + pos * 170
        im = NIMG[k]
        if dim < 1:
            im = im.copy(); a = im.getchannel("A").point(lambda v: int(v * dim)); im.putalpha(a)
        paste_scaled(img, im, W / 2 + buzz, y, s)
    # Cheddar: sleeps -> woken up -> thinks
    if t < 2.6:
        br = 0.02 * math.sin(t * 2.5)
        paste_sq(img, P["sleep"], W / 2, 1720, 0.4, 1 + br, 1 - br, 0)
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1; a = math.sin(ph * math.pi)
            col = tuple(int(CREAM[c] * a + NIGHT[c] * (1 - a)) for c in range(3))
            d.text((W / 2 + 160 + k * 30, 1390 - ph * 100 - k * 30), "z", font=font("Black", 40 + k * 10), fill=col)
    elif t < FINAL_T:
        sh = 4 * math.sin(t * 40)
        alive(t, 2.6, 0.32, W / 2 + sh, 1740, img, src=P["shock"], jump=250)
    else:
        alive(t, FINAL_T, 0.32, W / 2, 1740, img, src=P["think"], jump=0)
        c = ease_back((t - FINAL_T - 0.15) / 0.3)
        if c > 0:
            card = Image.new("RGBA", (920, 330), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
            cd.rounded_rectangle((0, 0, 920, 330), 56, fill=YEL)
            cd.text((460, 80), "Отвечаете после 22:00?", font=font("Black", 62), fill=DARK, anchor="mm")
            for k, word in enumerate(["да", "нет"]):
                x = 290 + k * 340
                cd.rounded_rectangle((x - 120, 150, x + 120, 250), 50, fill=WHITE)
                cd.text((x, 200), word, font=font("Black", 60), fill=DARK, anchor="mm")
            cd.text((460, 295), "пишите в комментариях", font=font("Bold", 34), fill=NAVY, anchor="mm")
            paste_scaled(img, card, W / 2, 900, c)
        l = ease_out((t - FINAL_T - 0.8) / 0.3)
        if l > 0:
            col = tuple(int(CREAM[k] * l + NIGHT[k] * (1 - l)) for k in range(3))
            d.text((W / 2, 1300), "Лайк, если узнали себя", font=font("Bold", 48), fill=col, anchor="mm")
    return img

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        ts = [0.0, 0.6, 2.8, 4.0, 7.0]
        s = Image.new("RGB", (5 * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save("nm_prev.png")
    else:
        render("nm", frame, 9.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nm.mp4", "-c", "copy", "-movflags", "+faststart",
                        "cheddar_reel_08_night.mp4"], check=True)
