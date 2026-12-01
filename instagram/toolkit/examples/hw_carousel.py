import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
import os
from pay_reminders import canvas, left, page_dots, wrap, paste_sq, Image, ImageDraw, font, YEL, CREAM, SAND, NAVY, DARK, WHITE, text_c
OUT = "post06"; os.makedirs(OUT, exist_ok=True)
TOTAL = 7
PT = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["shock", "think", "point", "laugh", "detective", "wave", "celebrate"]}

TIPS = [("Спросить, что помешало", "Без допроса: «Что было сложнее всего?» Часто задание не сделано, потому что непонятно, с чего начать.", "think"),
        ("Начать вместе", "Пять минут на занятии на первое задание снимают ступор, и остальное ученик доделает сам.", "point"),
        ("Уменьшить, но не отменять", "Одно сделанное задание лучше пяти несделанных. Объём вернём, когда пойдёт.", "laugh"),
        ("Договориться о сроке", "Конкретно: «Пришли фото решения до среды». Размытое «к следующему разу» легко забыть.", "detective"),
        ("Подключить родителей — мягко", "Если повторяется, короткое спокойное сообщение без упрёков. Шаблон есть в нашем PDF.", "wave")]

def cover():
    img, d = canvas(YEL)
    left(d, 80, 110, "Ученик не сделал\nдомашку", font("Black", 104), DARK, spacing=4)
    left(d, 80, 370, "5 спокойных ходов", font("Black", 70), NAVY)
    pf = font("Black", 40); txt = "без нервов и нотаций"
    tw = d.textbbox((0, 0), txt, font=pf)[2]
    d.rounded_rectangle((80, 490, 80 + tw + 70, 572), 41, fill=WHITE)
    d.text((80 + (tw + 70) / 2, 531), txt, font=pf, fill=DARK, anchor="mm")
    paste_sq(img, PT["shock"], 720, 1330, 0.6, 1, 1, 0)
    d.text((80, 1240), "листайте →", font=font("Bold", 40), fill=NAVY)
    return img

import re
def glue(t):
    # keep short words (prepositions, «к) attached to the next word
    return re.sub(r"(?<!\S)(«?[\wё]{1,2}) ", lambda m: m.group(1) + "\u00a0", t)

def tip(k, title, body, pose):
    title, body = glue(title), glue(body)
    bg = CREAM if k % 2 else SAND
    img, d = canvas(bg)
    d.ellipse((80, 100, 190, 210), fill=NAVY)
    d.text((135, 157), str(k), font=font("Black", 66), fill=WHITE, anchor="mm")
    tl = wrap(d, title, font("Black", 84), 900)
    y = left(d, 80, 260, "\n".join(tl), font("Black", 84), DARK, spacing=4) + 30
    bl = wrap(d, body, font("SemiBold", 54), 900)
    y = left(d, 80, y, "\n".join(bl), font("SemiBold", 54), DARK, spacing=14)
    room = 1300 - (y + 40)
    sc = min(0.34, room / PT[pose].height)
    if sc > 0.12: paste_sq(img, PT[pose], 830, 1300, sc, 1, 1, 0)
    page_dots(d, k, TOTAL, 1300)
    return img

def final():
    img, d = canvas(NAVY)
    text_c(d, 120, "Сохраните,", font("Black", 96), CREAM)
    text_c(d, 240, "пригодится уже\nна этой неделе", font("Bold", 56), SAND, spacing=10)
    d.rounded_rectangle((110, 450, 970, 610), 44, fill=YEL)
    text_c(d, 478, "А что работает у вас?\nПишите в комментариях", font("Black", 48), DARK, spacing=10)
    text_c(d, 690, "Шаблон для родителей — в PDF:\nнапишите «Сыр», пришлю в личку", font("Bold", 44), CREAM, spacing=12)
    paste_sq(img, PT["celebrate"], 540, 1320, 0.36, 1, 1, 0)
    return img

if __name__ == "__main__":
    slides = [cover()] + [tip(k, *t) for k, t in enumerate(TIPS, 1)] + [final()]
    for i, s in enumerate(slides, 1): s.convert("RGB").save(f"{OUT}/post06_slide{i}.jpg", quality=93)
    sh = Image.new("RGB", (4 * 310, 2 * 385), (128, 128, 128))
    for i in range(TOTAL):
        sh.paste(Image.open(f"{OUT}/post06_slide{i + 1}.jpg").resize((300, 375)), ((i % 4) * 310, (i // 4) * 385))
    sh.save("sheet_hw.png")
