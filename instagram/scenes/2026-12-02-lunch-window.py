"""Рилс 02.12.2026: «Единственное окно» — в четверг в 17:00 у репетитора обед, и именно это время просят все родители."""
import sys as _s, os as _o
_s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit"))
from render import *
import sfx

TK = _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit")
P = {n: Image.open(f"{TK}/poses/{n}.webp").convert("RGBA") for n in ["shock", "think", "hide", "laugh", "point"]}
RED = (214, 72, 60); GREY = (120, 105, 100); GREEN = (220, 248, 198)

# (время появления, отправитель, время в чате, текст)
MSG = [(0.15, "Мама Кати", "12:04", "А в четверг в 17:00 можно?"),
       (1.7, "Мама Пети", "12:31", "Нам бы четверг, 17:00"),
       (3.2, "Папа Димы", "13:10", "Четверг в 17 свободен?"),
       (4.6, "Мама Лизы", "13:42", "Говорят, у вас окно в четверг!")]
FINAL_T = 6.4
DUR = 9.4
CH = [(0.75, "shock", "Это же мой обед!"),
      (2.0, "think", "Может, совпадение?"),
      (3.45, "hide", "Их уже трое…"),
      (4.9, "laugh", "Окно знаменитое!")]
ROWS = [("15:00", "урок"), ("16:00", "урок"), ("17:00", "обед"), ("18:00", "урок")]

def bubble_msg(who, text, tm):
    f1, f2, f3 = font("Bold", 32), font("SemiBold", 46), font("Medium", 28)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = max(tmp.textbbox((0, 0), text, font=f2)[2] + 72, tmp.textbbox((0, 0), who, font=f1)[2] + 160)
    h = 132
    im = Image.new("RGBA", (w + 12, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 34, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, w, h), 34, fill=GREEN)
    d.text((36, 20), who, font=f1, fill=(40, 120, 70))
    d.text((36, 62), text, font=f2, fill=DARK)
    d.text((w - 28, 24), tm, font=f3, fill=GREY, anchor="ra")
    return im
MIMG = [bubble_msg(w, t, tm) for _, w, tm, t in MSG]

def say(text):
    f = font("Black", 46)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=f)[2]
    w, h = tw + 70, 110
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 50, fill=NAVY)
    d.polygon([(w - 70, h * 0.35), (w - 70, h * 0.75), (w + 32, h * 0.45)], fill=NAVY)
    d.text((w / 2, h / 2), text, font=f, fill=WHITE, anchor="mm")
    return im
SAY = [say(s) for *_, s in CH]

def schedule(img, d, t, buzz):
    """Четверг: четыре строки, 17:00 — обед; строки въезжают в начале, «обед» мигает на каждое сообщение."""
    x0, y0, rw, rh = 150, 500, 780, 62
    d.text((x0, y0 - 6), "Четверг", font=font("Black", 40), fill=NAVY, anchor="ls")
    asks = sum(1 for t0, *_ in MSG if t >= t0)
    for k, (tm, what) in enumerate(ROWS):
        a = ease_out((t + 0.12 - 0.04 * k) / 0.25)
        if a <= 0: continue
        y = y0 + 14 + k * (rh + 10)
        x = x0 + (1 - a) * 160
        lunch = what == "обед"
        flash = 0
        for t0, *_ in MSG:
            if 0 <= t - t0 < 0.5: flash = 1 - (t - t0) / 0.5
        fill = YEL if lunch else (240, 232, 220)
        if lunch and flash > 0:
            fill = tuple(int(YEL[c] * (1 - flash) + PINK[c] * flash) for c in range(3))
        bx = buzz if lunch else 0
        d.rounded_rectangle((x + bx, y, x + rw + bx, y + rh), 20, fill=fill)
        d.text((x + 28 + bx, y + rh / 2), tm, font=font("Bold", 36), fill=DARK, anchor="lm")
        d.text((x + 190 + bx, y + rh / 2), what, font=font("Black" if lunch else "Medium", 36), fill=DARK if lunch else GREY, anchor="lm")
        if lunch and asks:
            # счётчик желающих справа
            cx, cy = x + rw - 60 + bx, y + rh / 2
            d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=RED)
            d.text((cx, cy), str(asks), font=font("Black", 32), fill=WHITE, anchor="mm")

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    buzz = 0
    for t0, *_ in MSG:
        if 0 <= t - t0 < 0.3: buzz = 9 * math.sin((t - t0) * 90) * (1 - (t - t0) / 0.3)
    d.text((W / 2, 360), "Репетиторы, знакомо?", font=font("Black", 72), fill=DARK, anchor="mm")
    dim = 1 - clamp((t - FINAL_T) / 0.3)
    if dim > 0:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        schedule(layer, ld, t, buzz)
        shown = [k for k, (t0, *_) in enumerate(MSG) if t >= t0]
        base_y, step = 830, 155
        vis = shown[-3:]
        for pos, k in enumerate(vis):
            t0 = MSG[k][0]
            s = ease_back((t - t0) / 0.25)
            y = base_y + pos * step
            if len(shown) > 3 and k != vis[-1]:
                lt = MSG[shown[-1]][0]
                y += step * (1 - ease_out((t - lt) / 0.25))
            if s > 0.01:
                im = MIMG[k]
                sc = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                layer.alpha_composite(sc, (int(70 + buzz * (k == shown[-1])), int(y)))
        if dim < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * dim)))
        img.alpha_composite(layer)
    if t < FINAL_T:
        cur = None
        for k, (t0, pose, line) in enumerate(CH):
            if t >= t0: cur = k
        if cur is not None:
            t0, pose, line = CH[cur]
            sh = 3 * math.sin(t * 40) if pose == "shock" else 0
            alive(t, t0, 0.29, 770 + sh, 1600, img, src=P[pose], jump=400 if cur == 0 else 120)
            b = ease_back((t - t0 - 0.15) / 0.25)
            if b > 0:
                sb = SAY[cur]
                paste_scaled(img, sb, 70 + sb.width / 2, 1450, b)
    else:
        alive(t, FINAL_T, 0.33, W / 2, 1600, img, src=P["point"], jump=0)
        c = ease_back((t - FINAL_T - 0.15) / 0.3)
        if c > 0:
            card = Image.new("RGBA", (860, 330), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
            cd.rounded_rectangle((0, 0, 860, 330), 56, fill=YEL)
            cd.text((430, 80), "Отдадите обеденное", font=font("Black", 58), fill=DARK, anchor="mm")
            cd.text((430, 155), "окно ученику?", font=font("Black", 58), fill=DARK, anchor="mm")
            cd.rounded_rectangle((180, 210, 680, 290), 40, fill=WHITE)
            cd.text((430, 250), "да или нет", font=font("Black", 46), fill=NAVY, anchor="mm")
            paste_scaled(img, card, W / 2, 760, c)
        l = ease_out((t - FINAL_T - 0.8) / 0.3)
        if l > 0:
            col = tuple(int(DARK[k] * l + CREAM[k] * (1 - l)) for k in range(3))
            d.text((W / 2, 990), "Лайк, если узнали себя", font=font("Bold", 48), fill=col, anchor="mm")
    return img

EVENTS = []
for t0, *_ in MSG: EVENTS += [(t0, sfx.phone_buzz()), (t0 + 0.05, sfx.msg_tone())]
EVENTS += [(0.8, sfx.oy()), (2.05, sfx.hmm()), (3.5, sfx.oy()), (4.95, sfx.giggle()), (6.45, sfx.aha()), (6.6, sfx.ding())]

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "../work"
    if sys.argv[1] == "preview":
        ts = [0.0, 0.3, 1.2, 2.5, 3.9, 5.4, 8.0]
        s = Image.new("RGB", (len(ts) * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save(f"{out}/lw_prev.png")
        for t in [0.3, 3.9, 5.4, 8.0]:
            frame(int(t * 30), 0).convert("RGB").save(f"{out}/lw_{t}.png")
    else:
        cwd = _o.getcwd(); _o.chdir(out)
        render("lw", frame, DUR)
        sfx.mix(EVENTS, DUR, "lw.wav")
        sfx.mux("lw.mp4", "lw.wav", "lw_final.mp4")
        _o.chdir(cwd)
