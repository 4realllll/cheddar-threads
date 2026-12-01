import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import subprocess
from render import *

ROWS = [(1, "«Ничего страшного»"), (2, "Списываю"), (3, "Предлагаю перенос")]
BX0, BX1, BY0, RH = 80, 1000, 430, 170

def bubble2(l1, l2=None, w=680):
    h = 150 if l2 is None else 210
    im = Image.new("RGBA", (w, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 48, fill=WHITE)
    d.polygon([(w - 170, h - 6), (w - 90, h - 6), (w - 60, h + 55)], fill=WHITE)
    if l2 is None:
        d.text((w / 2, h / 2), l1, font=font("Black", 64), fill=DARK, anchor="mm")
    else:
        d.text((w / 2, 70), l1, font=font("Black", 54), fill=DARK, anchor="mm")
        d.text((w / 2, 145), l2, font=font("Bold", 46), fill=NAVY, anchor="mm")
    return im

B_SHOCK = bubble2("Все за перенос?!")
B_VOTE = bubble2("Тогда и я за!")
B_WIN = bubble2("Побеждает перенос.", "Единогласно.")

def frame(i, n):
    t = i / FPS
    img = Image.new("RGBA", (W, H), YEL + (255,)); d = ImageDraw.Draw(img)
    text_c(d, 250, "Итоги голосования", font("Black", 86), DARK)
    text_c(d, 350, "Отмена за 30 минут", font("Bold", 50), NAVY)
    # board
    d.rounded_rectangle((BX0, BY0 + 10, BX1, BY0 + 3 * RH + 50), 44, fill=(225, 170, 50))
    d.rounded_rectangle((BX0, BY0, BX1, BY0 + 3 * RH + 40), 44, fill=WHITE)
    for k, (num, label) in enumerate(ROWS):
        y = BY0 + 20 + k * RH
        cy = y + RH / 2
        win = (num == 3 and t > 4.4)
        if win:
            a = ease_out((t - 4.4) / 0.3)
            col = tuple(int(255 * (1 - a) + c * a) for c in (255, 236, 190))
            d.rounded_rectangle((BX0 + 16, y + 6, BX1 - 16, y + RH - 6), 32, fill=col)
        if k: d.line((BX0 + 40, y, BX1 - 40, y), fill=(235, 228, 215), width=3)
        d.ellipse((BX0 + 40, cy - 40, BX0 + 120, cy + 40), fill=NAVY)
        d.text((BX0 + 80, cy + 2), str(num), font=font("Black", 48), fill=WHITE, anchor="mm")
        d.text((BX0 + 150, cy - (14 if win else 0)), label, font=font("Black", 50), fill=DARK, anchor="lm")
        if win and t > 4.7:
            d.text((BX0 + 150, cy + 36), "+ голос Чеддера", font=font("Bold", 34), fill=NAVY, anchor="lm")
        # count
        p = ease_back((t - 0.35 - k * 0.3) / 0.25)
        if win:
            q = ease_back((t - 4.4) / 0.3)
            cnt, sc = "3", q
        else:
            cnt, sc = ("2" if num == 3 else "0"), p
        if sc > 0:
            ci = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            ImageDraw.Draw(ci).text((70, 70), cnt, font=font("Black", 96), fill=NAVY if win else DARK, anchor="mm")
            paste_scaled(img, ci, BX1 - 90, cy, sc)
    # Cheddar
    if 1.9 < t < 2.9:   # shock: shake
        u = t - 1.9
        paste_sq(img, MASCOT, 820, 1650, 0.42, 1.04, 0.97, 7 * math.sin(u * 55) * (1 - u))
    else:
        alive(t, 0.0, 0.42, 820, 1650, img, jump=0)
    # speech
    for b, t0, t1 in [(B_SHOCK, 1.9, 3.3), (B_VOTE, 3.4, 4.9), (B_WIN, 5.0, 99)]:
        if t0 <= t < t1:
            s = ease_back((t - t0) / 0.25)
            paste_scaled(img, b, 420, 1370, s)
    c = ease_out((t - 6.0) / 0.35)
    if c > 0:
        text_c(d, 1030, "Голосование продолжается —\nваш голос в комментариях", font("Bold", 48), DARK,
               spacing=10, alpha=c, base=YEL)
    return img

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        shots = [frame(0, 0), frame(int(2.2 * 30), 0), frame(int(4.0 * 30), 0), frame(int(8.0 * 30), 0)]
        s = Image.new("RGB", (4 * 370, 640), (128, 128, 128))
        for k, im in enumerate(shots): s.paste(im.convert("RGB").resize((360, 640)), (k * 370, 0))
        s.save("res_prev.png"); shots[3].convert("RGB").save("res_full.png")
    else:
        render("r1", frame, 9.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "r1.mp4", "-c", "copy",
                        "-movflags", "+faststart", "cheddar_reel_02_results_v2.mp4"], check=True)
