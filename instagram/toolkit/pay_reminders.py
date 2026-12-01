import os
from posts import *

OUT = "post04"; os.makedirs(OUT, exist_ok=True)
TOTAL = 7
PT = {n: Image.open(f"poses/{n}.webp").convert("RGBA") for n in ["point", "think", "wave", "laugh", "detective"]}

def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            test = (line + " " + w).strip()
            if d.textbbox((0, 0), test, font=f)[2] <= maxw: line = test
            else: out.append(line); line = w
        out.append(line)
    return out

def cover():
    img, d = canvas(YEL)
    left(d, 80, 110, "4 напоминания\nоб оплате", font("Black", 110), DARK, spacing=4)
    left(d, 80, 380, "от мягкого\nдо решительного", font("Black", 66), NAVY, spacing=6)
    d.rounded_rectangle((80, 570, 480, 650), 40, fill=WHITE)
    d.text((280, 610), "шаблоны внутри", font=font("Black", 42), fill=DARK, anchor="mm")
    paste_sq(img, PT["point"], 700, 1330, 0.55, 1, 1, 0)
    d.text((80, 1240), "листайте →", font=font("Bold", 40), fill=NAVY)
    return img

def rule():
    img, d = canvas(CREAM)
    left(d, 80, 110, "Главное правило", font("Black", 88), DARK)
    y = 300
    for t in ["Напоминайте заранее,\nа не когда уже должны.",
              "Факты вместо упрёков:\nдата и сколько занятий.",
              "Дайте простой вопрос,\nна который легко ответить."]:
        d.ellipse((80, y + 14, 112, y + 46), fill=YEL)
        y = left(d, 140, y, t, font("Bold", 54), DARK, spacing=10) + 56
    page_dots(d, 1, TOTAL, 1290)
    return img

TPL = [("Мягко", "за одно занятие до конца",
        "Здравствуйте! У Вани осталось одно занятие по абонементу. Продлеваем на следующий месяц?"),
       ("Дружески", "абонемент закончился",
        "Добрый день! Абонемент Вани закончился в четверг. Подскажите, когда удобно оплатить следующий?"),
       ("Уточняюще", "ответа нет пару дней",
        "Здравствуйте! Хочу уточнить по оплате: следующее занятие в понедельник, а перевода я пока не вижу. Может, он потерялся?"),
       ("Решительно", "вежливо, но с датой",
        "Здравствуйте! Чтобы время Вани в расписании осталось за ним, нужна оплата до воскресенья. Если планы изменились — напишите, я пойму.")]

def tpl_slide(k, name, when, text):
    bg = CREAM if k % 2 else SAND
    img, d = canvas(bg)
    # level meter
    for j in range(4):
        x = 80 + j * 70
        d.rounded_rectangle((x, 110, x + 54, 140), 15, fill=NAVY if j < k else d.shade)
    left(d, 80, 180, f"{k}. {name}", font("Black", 90), DARK)
    left(d, 80, 300, when, font("Bold", 50), NAVY)
    f = font("SemiBold", 54)
    lines = wrap(d, text, f, 760)
    h = 90 + len(lines) * 72
    y0 = 430
    d.rounded_rectangle((80, y0 + 8, 1000, y0 + h + 8), 44, fill=d.shade)
    d.rounded_rectangle((80, y0, 1000, y0 + h), 44, fill=(220, 248, 198))
    yy = y0 + 45
    for l in lines:
        d.text((130, yy), l, font=f, fill=DARK); yy += 72
    pose = ["wave", "laugh", "think", "detective"][k - 1]
    paste_sq(img, PT[pose], 840, 1300, 0.3, 1, 1, 0)
    page_dots(d, k + 1, TOTAL, 1290)
    return img

def final():
    img, d = canvas(NAVY)
    text_c(d, 130, "Сохраните,", font("Black", 96), CREAM)
    text_c(d, 255, "чтобы скопировать\nв нужный момент", font("Bold", 56), SAND, spacing=10)
    d.rounded_rectangle((110, 480, 970, 660), 44, fill=YEL)
    text_c(d, 508, "Какой вариант пишете вы?\n1, 2, 3 или 4?", font("Black", 50), DARK, spacing=10)
    text_c(d, 720, "Лайк, если хоть раз было\nнеловко напоминать", font("Bold", 46), CREAM, spacing=10)
    paste_sq(img, PT["think"], 540, 1330, 0.4, 1, 1, 0)
    return img

if __name__ == "__main__":
    slides = [cover(), rule()] + [tpl_slide(k, *t) for k, t in enumerate(TPL, 1)] + [final()]
    for i, s in enumerate(slides, 1): s.convert("RGB").save(f"{OUT}/post04_slide{i}.jpg", quality=93)
    from PIL import Image
    sh = Image.new("RGB", (4 * 310, 2 * 385), (128, 128, 128))
    for i in range(TOTAL):
        sh.paste(Image.open(f"{OUT}/post04_slide{i + 1}.jpg").resize((300, 375)), ((i % 4) * 310, (i // 4) * 385))
    sh.save("sheet_pay.png")
