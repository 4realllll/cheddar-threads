"""Рилс 03.12.2026 (спор): «Завтра контрольная — можно сегодня ещё одно занятие?» Голосование цифрой с шуточным 4-м вариантом."""
import sys as _s, os as _o
_s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit"))
from render import *
import sfx

TK = _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit")
P = {n: Image.open(f"{TK}/poses/{n}.webp").convert("RGBA") for n in ["shock", "think", "laugh", "point"]}
GREY = (120, 105, 100); GREEN = (220, 248, 198)

MSG = [(0.03, "20:47", "Завтра у Вани контрольная!"),
       (1.35, "20:47", "Можно сегодня ещё одно занятие?")]
# (время, поза, реплика или None, фаза: "big" — крупно по центру, "side" — справа у вариантов)
CH = [(0.7, "shock", "Сегодня?!", "big"),
      (1.85, "think", "Уже почти девять…", "big"),
      (2.9, "think", None, "side"),
      (4.7, "laugh", None, "side")]
OPT_T = [2.95, 3.35, 3.75, 4.75]
OPTS = [("Найду окно", "и проведу сегодня", False), ("Пришлю задания", "для повторения", False),
        ("Всё по плану", "занятие по расписанию", False), ("Перенести контрольную", "попробовать стоило", True)]
FINAL_T = 6.4
DUR = 9.5
HEAD = "Репетиторы, рассудите"

def bubble_msg(text, tm, who=True):
    f1, f2, f3 = font("Bold", 32), font("SemiBold", 46), font("Medium", 28)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = max(tmp.textbbox((0, 0), text, font=f2)[2] + 72, 400)
    h = 132
    im = Image.new("RGBA", (w + 12, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 34, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, w, h), 34, fill=GREEN)
    d.text((36, 20), "Мама Вани", font=f1, fill=(40, 120, 70))
    d.text((36, 62), text, font=f2, fill=DARK)
    d.text((w - 28, 24), tm, font=f3, fill=GREY, anchor="ra")
    return im
MIMG = [bubble_msg(t, tm) for _, tm, t in MSG]

def say(text):
    f = font("Black", 50)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=f)[2]
    w, h = tw + 80, 116
    im = Image.new("RGBA", (w + 40, h + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 54, fill=NAVY)
    d.polygon([(w * 0.55, h - 2), (w * 0.75, h - 2), (w * 0.72, h + 44)], fill=NAVY)
    d.text((w / 2, h / 2), text, font=f, fill=WHITE, anchor="mm")
    return im
SAY = {k: say(c[2]) for k, c in enumerate(CH) if c[2]}

def opt(n, title, sub, accent):
    w, h = 640, 124
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 32, fill=(200, 145, 30) if accent else (210, 200, 182))
    d.rounded_rectangle((0, 0, w, h), 32, fill=YEL if accent else WHITE)
    d.ellipse((22, 22, 102, 102), fill=NAVY)
    d.text((62, 62), str(n), font=font("Black", 48), fill=WHITE, anchor="mm")
    d.text((124, 42), title, font=font("Black", 38 if accent else 42), fill=DARK, anchor="lm")
    d.text((124, 90), sub, font=font("Bold", 32), fill=NAVY if accent else GREY, anchor="lm")
    return im
OIMG = [opt(k + 1, *o) for k, o in enumerate(OPTS)]

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    buzz = 0
    for t0, *_ in MSG:
        if 0 <= t - t0 < 0.3: buzz = 9 * math.sin((t - t0) * 90) * (1 - (t - t0) / 0.3)
    d.text((W / 2, 370), HEAD, font=font("Black", 64), fill=DARK, anchor="mm")
    for k, (t0, *_) in enumerate(MSG):
        s = ease_back((t - t0) / 0.25)
        if s > 0.01:
            im = MIMG[k]
            sc = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            img.alpha_composite(sc, (int(70 + buzz * (k == len([m for m in MSG if t >= m[0]]) - 1)), 460 + k * 150))
    for k, t0 in enumerate(OPT_T):
        s = ease_back((t - t0) / 0.25)
        if s > 0.01:
            paste_scaled(img, OIMG[k], 70 + OIMG[k].width / 2, 830 + k * 140, s, -2 if OPTS[k][2] else 0)
    cur = None
    for k, c in enumerate(CH):
        if t >= c[0]: cur = k
    if t >= FINAL_T:
        alive(t, FINAL_T, 0.24, 800, 1600, img, src=P["point"], jump=0)
        l = ease_out((t - FINAL_T - 0.1) / 0.3)
        if l > 0:
            col = tuple(int(NAVY[k] * l + CREAM[k] * (1 - l)) for k in range(3))
            d.text((70, 1420), "Пишите цифру", font=font("Black", 62), fill=col, anchor="ls")
            d.text((70, 1490), "в комментариях", font=font("Black", 62), fill=col, anchor="ls")
    elif cur is not None:
        t0, pose, line, ph = CH[cur]
        if ph == "big":
            sh = 3 * math.sin(t * 40) if pose == "shock" else 0
            alive(t, t0, 0.34, 540 + sh, 1560, img, src=P[pose], jump=400 if cur == 0 else 120)
            b = ease_back((t - t0 - 0.15) / 0.25)
            if b > 0: paste_scaled(img, SAY[cur], 470, 1010, b)
        else:
            alive(t, t0, 0.24, 800, 1600, img, src=P[pose], jump=200 if cur == 2 else 90)
    return img

EVENTS = []
for t0, *_ in MSG: EVENTS += [(t0, sfx.phone_buzz()), (t0 + 0.05, sfx.msg_tone())]
EVENTS += [(0.75, sfx.oy()), (1.95, sfx.hmm())]
EVENTS += [(t0, sfx.tick()) for t0 in OPT_T[:3]]
EVENTS += [(4.75, sfx.giggle()), (6.45, sfx.aha()), (6.6, sfx.ding())]

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "../work"
    if sys.argv[1] == "preview":
        ts = [0.0, 0.3, 1.0, 2.2, 3.9, 5.4, 8.0]
        s = Image.new("RGB", (len(ts) * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save(f"{out}/tt_prev.png")
        for t in [0.3, 1.0, 2.2, 5.4, 8.0]:
            frame(int(t * 30), 0).convert("RGB").save(f"{out}/tt_{t}.png")
    else:
        cwd = _o.getcwd(); _o.chdir(out)
        render("tt", frame, DUR)
        sfx.mix(EVENTS, DUR, "tt.wav")
        sfx.mux("tt.mp4", "tt.wav", "tt_final.mp4")
        _o.chdir(cwd)
