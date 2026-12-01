"""Рилс 01.12.2026: «Мы чуть-чуть опоздаем» — урок в 16:00, сообщения мамы, развязка «А можно сегодня подольше?»."""
import sys as _s, os as _o
_s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit"))
import subprocess
from render import *
import sfx

TK = _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit")
P = {n: Image.open(f"{TK}/poses/{n}.webp").convert("RGBA") for n in ["think", "shock", "wave", "laugh"]}
RED = (214, 72, 60); GREY = (120, 105, 100); GREEN = (220, 248, 198)

MSG = [(0.15, "15:59", "Мы чуть-чуть опоздаем"),
       (1.6, "16:06", "Уже едем!"),
       (3.0, "16:13", "Паркуемся"),
       (4.3, "16:19", "Всё, мы на месте!"),
       (5.2, "16:19", "А можно сегодня подольше?")]
FINAL_T = 6.6
DUR = 9.6
# Cheddar: (start, pose, line)
CH = [(0.9, "think", "Ничего, подождём!"),
      (3.0, "shock", "Уже 13 минут…"),
      (4.3, "wave", "Ура, пришли!"),
      (5.4, "laugh", "Вот это поворот!")]

def bubble_msg(text, tm):
    f1, f2, f3 = font("Bold", 34), font("SemiBold", 50), font("Medium", 30)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    tw = max(tmp.textbbox((0, 0), text, font=f2)[2] + 72, tmp.textbbox((0, 0), "Мама Вани", font=f1)[2] + 160)
    w, h = tw, 140
    im = Image.new("RGBA", (w + 12, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 34, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, w, h), 34, fill=GREEN)
    d.text((36, 22), "Мама Вани", font=f1, fill=(40, 120, 70))
    d.text((36, 66), text, font=f2, fill=DARK)
    d.text((w - 28, 26), tm, font=f3, fill=GREY, anchor="ra")
    return im
MIMG = [bubble_msg(t, tm) for _, tm, t in MSG]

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

def clock_at(t):
    cur = MSG[0][1]
    for t0, tm, _ in MSG:
        if t >= t0: cur = tm
    return cur

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    buzz = 0
    for t0, *_ in MSG:
        if 0 <= t - t0 < 0.3: buzz = 9 * math.sin((t - t0) * 90) * (1 - (t - t0) / 0.3)
    d.text((W / 2, 370), "Репетиторы, знакомо?", font=font("Black", 72), fill=DARK, anchor="mm")
    d.text((W / 2, 470), "урок в 16:00", font=font("Bold", 44), fill=GREY, anchor="mm")
    cl = clock_at(t)
    late = cl != "15:59"
    # clock flips: small pop on change
    pop = 1.0
    for t0, tm, _ in MSG[1:]:
        if 0 <= t - t0 < 0.25: pop = 0.85 + 0.15 * ease_back((t - t0) / 0.25)
    cf = font("Black", int(180 * pop))
    d.text((W / 2 + buzz, 610), cl, font=cf, fill=RED if late else NAVY, anchor="mm")
    # chat: newest at the bottom, max 3 visible, older scroll up and fade
    dim = 1 - 1.0 * clamp((t - FINAL_T) / 0.3)
    shown = [k for k, (t0, *_) in enumerate(MSG) if t >= t0]
    base_y = 760; step = 165
    vis = shown[-3:]
    for pos, k in enumerate(vis):
        t0 = MSG[k][0]
        s = ease_back((t - t0) / 0.25)
        # slide: when a new message comes, the stack moves up smoothly
        y = base_y + pos * step
        if len(shown) > 3 and k != vis[-1]:
            lt = MSG[shown[-1]][0]
            y += step * (1 - ease_out((t - lt) / 0.25))
        im = MIMG[k]
        if dim < 1:
            im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * dim)))
        if s > 0.01:
            sc = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            img.alpha_composite(sc, (int(70 + buzz * (k == shown[-1])), int(y)))
    # Cheddar reacts
    if t < FINAL_T:
        cur = None
        for k, (t0, pose, line) in enumerate(CH):
            if t >= t0: cur = k
        if cur is not None:
            t0, pose, line = CH[cur]
            sh = 3 * math.sin(t * 40) if pose == "shock" else 0
            alive(t, t0, 0.31, 760 + sh, 1600, img, src=P[pose], jump=400 if cur == 0 else 120)
            b = ease_back((t - t0 - 0.15) / 0.25)
            if b > 0:
                sb = SAY[cur]
                paste_scaled(img, sb, 70 + sb.width / 2, 1440, b)
    else:
        alive(t, FINAL_T, 0.33, W / 2, 1600, img, src=P["think"], jump=0)
        c = ease_back((t - FINAL_T - 0.15) / 0.3)
        if c > 0:
            card = Image.new("RGBA", (880, 330), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
            cd.rounded_rectangle((0, 0, 880, 330), 56, fill=YEL)
            cd.text((440, 80), "Сколько минут опоздания", font=font("Black", 58), fill=DARK, anchor="mm")
            cd.text((440, 155), "вы ждёте спокойно?", font=font("Black", 58), fill=DARK, anchor="mm")
            cd.rounded_rectangle((170, 210, 710, 290), 40, fill=WHITE)
            cd.text((440, 250), "пишите цифру", font=font("Black", 46), fill=NAVY, anchor="mm")
            paste_scaled(img, card, W / 2, 880, c)
        l = ease_out((t - FINAL_T - 0.8) / 0.3)
        if l > 0:
            col = tuple(int(DARK[k] * l + CREAM[k] * (1 - l)) for k in range(3))
            d.text((W / 2, 1110), "Лайк, если узнали себя", font=font("Bold", 48), fill=col, anchor="mm")
    return img

EVENTS = []
for t0, *_ in MSG: EVENTS += [(t0, sfx.phone_buzz()), (t0 + 0.05, sfx.msg_tone())]
EVENTS += [(0.95, sfx.hi()), (3.05, sfx.oy()), (4.4, sfx.aha()), (5.45, sfx.giggle()), (6.6, sfx.hmm()), (6.85, sfx.ding())]

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "../work"
    if sys.argv[1] == "preview":
        ts = [0.0, 0.5, 1.4, 3.3, 4.6, 5.8, 8.0]
        s = Image.new("RGB", (len(ts) * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save(f"{out}/late_prev.png")
        for t in [0.5, 5.8, 8.0]:
            frame(int(t * 30), 0).convert("RGB").save(f"{out}/late_{t}.png")
    else:
        cwd = _o.getcwd(); _o.chdir(out)
        render("late", frame, DUR)
        sfx.mix(EVENTS, DUR, "late.wav")
        sfx.mux("late.mp4", "late.wav", "late_final.mp4")
        _o.chdir(cwd)
