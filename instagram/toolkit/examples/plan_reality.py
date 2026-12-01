import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess
from render import *

P = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["shock", "hide", "think"]}
RED = (214, 72, 60)
GREY = (120, 105, 100)
CX0, CX1, CY0, RH = 90, 990, 420, 132

# row: (time, label)  -> events change them
ROWS = [["10:00", "Маша"], ["12:00", "Петя"], ["14:00", "Обед"], ["17:00", "Ваня"], ["21:00", "Отдых"]]
# events: (t, row, kind, msg, new_time, new_label)
EV = [(1.6, 0, "move", "Маша: можно на час позже?", "11:00", None),
      (2.4, 1, "strike", "Петя: мы заболели", None, None),
      (3.2, 2, "replace", "Катя: а можно сегодня в 14?", None, "Катя"),
      (4.0, 3, "question", "Ваня: а у нас сегодня занятие?", None, None),
      (4.8, 4, "replace", None, None, "Отдых: в субботу?")]
FINAL_T = 5.9

def chat(msg):
    who, text = msg.split(": ", 1)
    f1, f2 = font("Bold", 36), font("SemiBold", 46)
    tw = max(ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), s, font=f)[2] for s, f in [(who, f1), (text, f2)])
    w = tw + 80
    im = Image.new("RGBA", (w + 12, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, 160), 36, fill=(0, 0, 0, 60))
    d.rounded_rectangle((0, 0, w, 150), 36, fill=(220, 248, 198))
    d.text((40, 28), who, font=f1, fill=(40, 120, 70))
    d.text((40, 76), text, font=f2, fill=DARK)
    return im

CHATS = {k: chat(e[3]) for k, e in enumerate(EV) if e[3]}

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    # header: plan -> reality
    if t < 1.5:
        text_c(d, 200, "Репетиторы,\nэто ваш план на день?", font("Black", 72), DARK, spacing=10)
    else:
        a = ease_back((t - 1.5) / 0.25)
        hd = Image.new("RGBA", (900, 140), (0, 0, 0, 0))
        ImageDraw.Draw(hd).text((450, 70), "Реальность:", font=font("Black", 96), fill=RED, anchor="mm")
        paste_scaled(img, hd, W / 2, 270, a)
    # planner card
    shake = 0
    if 4.8 < t < 5.4: shake = 8 * math.sin(t * 60)
    d.rounded_rectangle((CX0 + shake, CY0 + 10, CX1 + shake, CY0 + 5 * RH + 50), 40, fill=(225, 214, 195))
    d.rounded_rectangle((CX0 + shake, CY0, CX1 + shake, CY0 + 5 * RH + 40), 40, fill=WHITE)
    for r, (tm, lb) in enumerate(ROWS):
        y = CY0 + 20 + r * RH; cy = y + RH / 2
        if r: d.line((CX0 + 40 + shake, y, CX1 - 40 + shake, y), fill=(236, 228, 214), width=3)
        tm_cur, lb_cur, strike, q = tm, lb, 0, 0
        for (te, row, kind, msg, nt, nl) in EV:
            if row != r or t < te + 0.25: continue
            p = clamp((t - te - 0.25) / 0.2)
            if kind == "move": tm_cur = nt
            if kind == "strike": strike = p
            if kind == "replace": lb_cur = nl
            if kind == "question": q = ease_back((t - te - 0.25) / 0.25)
        changed = any(row == r and t >= te + 0.25 for (te, row, *_ ) in EV)
        col_t = RED if changed else NAVY
        d.text((CX0 + 50 + shake, cy), tm_cur, font=font("Black", 56), fill=col_t, anchor="lm")
        lf = font("Black", 56) if len(lb_cur) < 12 else font("Black", 46)
        d.text((CX0 + 260 + shake, cy), lb_cur, font=lf, fill=DARK if not strike else (170, 160, 155), anchor="lm")
        if strike:
            lw = d.textbbox((0, 0), lb_cur, font=lf)[2]
            d.line((CX0 + 250 + shake, cy, CX0 + 250 + shake + (lw + 20) * strike, cy), fill=RED, width=8)
        tick = ease_back((t - 0.15 - r * 0.22) / 0.2) if t < 1.5 else max(0, 1 - (t - 1.5) / 0.2)
        if tick > 0:
            ti = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); td = ImageDraw.Draw(ti)
            td.ellipse((0, 0, 80, 80), fill=(70, 170, 100)); check(td, 18, 22, 44, WHITE, 8)
            paste_scaled(img, ti, CX1 - 80 + shake, cy, tick)
        if q > 0:
            qi = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); qd = ImageDraw.Draw(qi)
            qd.ellipse((0, 0, 90, 90), fill=YEL); qd.text((45, 47), "?", font=font("Black", 64), fill=DARK, anchor="mm")
            paste_scaled(img, qi, CX1 - 80 + shake, cy, q)
    # chat message of the current event
    if t < FINAL_T:
        for k, (te, row, kind, msg, nt, nl) in enumerate(EV):
            nxt = EV[k + 1][0] if k + 1 < len(EV) else FINAL_T
            if msg and te <= t < nxt:
                s = ease_back((t - te) / 0.22)
                paste_scaled(img, CHATS[k], 470, 1250, s)
    # Cheddar reacts: shock from 2.6, hides when rest is cancelled
    if 2.5 <= t < 4.9:
        sh = 3 * math.sin(t * 40) if t > 3.6 else 0
        alive(t, 2.5, 0.27, 870 + sh, 1700, img, src=P["shock"], jump=400)
    elif 4.9 <= t < FINAL_T:
        k = ease_back((t - 4.9) / 0.2)
        paste_sq(img, P["hide"], 870 + 5 * math.sin(t * 38), 1700, 0.27 * k, 1, 1, 0)
    elif t >= FINAL_T:
        alive(t, FINAL_T, 0.33, 800, 1730, img, src=P["think"], jump=0)
        c = ease_back((t - FINAL_T - 0.2) / 0.3)
        if c > 0:
            pill = Image.new("RGBA", (920, 230), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle((0, 0, 920, 230), 60, fill=YEL)
            pd.text((460, 72), "Сколько переносов", font=font("Black", 62), fill=DARK, anchor="mm")
            pd.text((460, 155), "было у вас на этой неделе?", font=font("Black", 52), fill=DARK, anchor="mm")
            paste_scaled(img, pill, W / 2, 1255, c)
    return img

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        ts = [0.0, 2.0, 3.5, 5.2, 8.5]
        s = Image.new("RGB", (5 * 250, 444), (128, 128, 128))
        for k, t in enumerate(ts): s.paste(frame(int(t * 30), 0).convert("RGB").resize((240, 427)), (k * 250, 0))
        s.save("pr_prev.png"); frame(int(5.2 * 30), 0).convert("RGB").save("pr_full.png")
    else:
        render("pr", frame, 9.5)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pr.mp4", "-c", "copy", "-movflags", "+faststart",
                        "cheddar_reel_05_plan.mp4"], check=True)
