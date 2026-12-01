import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import os
from pay_reminders import canvas, left, page_dots, wrap, paste_sq, Image, ImageDraw, font, YEL, CREAM, SAND, NAVY, DARK, WHITE, text_c
from templates_data import SECTIONS
OUT = "post05"; os.makedirs(OUT, exist_ok=True)
TOTAL = 5
PT = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["point", "wave", "think", "hide", "celebrate"]}
ALL = [it for s in SECTIONS for it in s[1]]
PICK = [(ALL[0], "wave"), (ALL[4], "think"), (ALL[8], "hide")]

def cover():
    img, d = canvas(YEL)
    left(d, 80, 110, "3 сообщения\nродителям,", font("Black", 110), DARK, spacing=4)
    left(d, 80, 380, "которые экономят\nнервы", font("Black", 66), NAVY, spacing=6)
    pf = font("Black", 40); txt = "копируйте и отправляйте"
    tw = d.textbbox((0, 0), txt, font=pf)[2]
    d.rounded_rectangle((80, 570, 80 + tw + 70, 652), 41, fill=WHITE)
    d.text((80 + (tw + 70) / 2, 611), txt, font=pf, fill=DARK, anchor="mm")
    paste_sq(img, PT["point"], 700, 1330, 0.55, 1, 1, 0)
    d.text((80, 1240), "листайте →", font=font("Bold", 40), fill=NAVY)
    return img

def tpl(k, item, pose):
    name, text = item
    bg = CREAM if k % 2 else SAND
    img, d = canvas(bg)
    d.ellipse((80, 100, 180, 200), fill=NAVY)
    d.text((130, 152), str(k), font=font("Black", 60), fill=WHITE, anchor="mm")
    lines_t = wrap(d, name, font("Black", 78), 900)
    yy = left(d, 80, 240, "\n".join(lines_t), font("Black", 78), DARK, spacing=4)
    f = font("SemiBold", 50)
    lines = wrap(d, text, f, 780)
    h = 80 + len(lines) * 66
    y0 = yy + 40
    d.rounded_rectangle((80, y0 + 8, 1000, y0 + h + 8), 44, fill=d.shade)
    d.rounded_rectangle((80, y0, 1000, y0 + h), 44, fill=(220, 248, 198))
    ty = y0 + 40
    for l in lines: d.text((125, ty), l, font=f, fill=DARK); ty += 66
    room = 1300 - (y0 + h + 30)
    sc = min(0.3, room / PT[pose].height)
    if sc > 0.12: paste_sq(img, PT[pose], 850, 1300, sc, 1, 1, 0)
    page_dots(d, k, TOTAL, 1300)
    return img

def final():
    img, d = canvas(NAVY)
    text_c(d, 110, "Ещё 12 шаблонов", font("Black", 92), CREAM)
    text_c(d, 225, "в одном PDF: учёба, расписание,\nнепростые разговоры", font("Bold", 46), SAND, spacing=10)
    pdf = Image.open("assets/pdfcover.jpg").convert("RGBA")
    pw = 330; ph = int(pw * pdf.height / pdf.width)
    pdf = pdf.resize((pw, ph)).rotate(-5, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pdf, (110, 430))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((500, 470, 990, 760), 44, fill=YEL)
    text_c_box = [("Напишите", 52), ("«Сыр»", 96), ("в комментариях", 46)]
    y = 495
    for t, sz in text_c_box:
        d.text((745, y + sz / 2), t, font=font("Black", sz), fill=DARK, anchor="mm"); y += sz + 18
    d.text((745, 800), "пришлю в личку", font=font("Bold", 46), fill=CREAM, anchor="mm")
    d.text((110, 1050), "Лайк, если пригодилось", font=font("Bold", 46), fill=SAND)
    paste_sq(img, PT["celebrate"], 830, 1310, 0.26, 1, 1, 0)
    return img

if __name__ == "__main__":
    slides = [cover()] + [tpl(k, it, p) for k, (it, p) in enumerate(PICK, 1)] + [final()]
    for i, s in enumerate(slides, 1): s.convert("RGB").save(f"{OUT}/post05_slide{i}.jpg", quality=93)
    sh = Image.new("RGB", (5 * 250, 315), (128, 128, 128))
    for i in range(TOTAL):
        sh.paste(Image.open(f"{OUT}/post05_slide{i + 1}.jpg").resize((240, 300)), (i * 250, 0))
    sh.save("sheet_parents.png")
