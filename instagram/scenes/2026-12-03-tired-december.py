"""Карусель 03.12.2026: «Ученик устал к концу полугодия: 5 способов оживить занятие»."""
import sys as _s, os as _o
TK = _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "toolkit")
_s.path.insert(0, TK)
import re
from pay_reminders import canvas, left, page_dots, wrap, paste_sq, Image, ImageDraw, font, YEL, CREAM, SAND, NAVY, DARK, WHITE, text_c
OUT = _s.argv[1] if len(_s.argv) > 1 else "../work/td"; _o.makedirs(OUT, exist_ok=True)
SLUG = "2026-12-03-tired-december"
TOTAL = 7
PT = {n: Image.open(f"{TK}/poses/{n}.webp").convert("RGBA") for n in ["think", "point", "detective", "detective_tablet", "laugh", "celebrate", "wave"]}

TIPS = [("Начните с того, что получается", "Пара минут на задание по силам — и ученик входит в ритм без сопротивления.", "point"),
        ("Поменяйте формат", "Пусть сегодня ученик объясняет вам. Или решите задачу наперегонки. Новое будит лучше кофе.", "laugh"),
        ("Дайте выбор", "«С какого задания начнём: с этого или с того?» Маленький выбор — и занятие уже немного «своё».", "think"),
        ("Верните задание из сентября", "То, что осенью не получалось, сейчас, скорее всего, решится. Ученик сам увидит, как вырос.", "detective_tablet"),
        ("Закончите на успехе", "Последнее задание — по силам. Пусть ученик уходит с «получилось», а не с «устал(а)».", "celebrate")]

def glue(t):
    t = t.replace(" —", "\u00a0—")
    return re.sub(r"(?<!\S)(«?[\wё]{1,2}) ", lambda m: m.group(1) + " ", t, flags=re.I)

def cover():
    img, d = canvas(YEL)
    left(d, 80, 110, "Ученик устал\nк концу\nполугодия", font("Black", 104), DARK, spacing=4)
    left(d, 80, 480, "5 способов оживить\nзанятие в декабре", font("Black", 58), NAVY, spacing=6)
    paste_sq(img, PT["think"], 700, 1300, 0.52, 1, 1, 0)
    d.text((80, 1220), "листайте →", font=font("Bold", 40), fill=NAVY)
    return img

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
    room = 1290 - (y + 40)
    sc = min(0.34, room / PT[pose].height)
    if sc > 0.12: paste_sq(img, PT[pose], 820, 1290, sc, 1, 1, 0)
    page_dots(d, k, TOTAL, 1300)
    return img

def final():
    img, d = canvas(NAVY)
    text_c(d, 120, "Сохраните,", font("Black", 96), CREAM)
    text_c(d, 240, "пригодится до самых\nканикул", font("Bold", 56), SAND, spacing=10)
    d.rounded_rectangle((110, 450, 970, 610), 44, fill=YEL)
    text_c(d, 478, "Как вы возвращаете интерес?\nПишите в комментариях", font("Black", 46), DARK, spacing=10)
    text_c(d, 690, "Шаблоны сообщений родителям — в PDF:\nнапишите «Сыр», пришлю в личку", font("Bold", 42), CREAM, spacing=12)
    paste_sq(img, PT["wave"], 540, 1320, 0.36, 1, 1, 0)
    return img

if __name__ == "__main__":
    slides = [cover()] + [tip(k, *t) for k, t in enumerate(TIPS, 1)] + [final()]
    for i, s in enumerate(slides, 1): s.convert("RGB").save(f"{OUT}/{SLUG}-{i}.jpg", quality=90)
    sh = Image.new("RGB", (4 * 310, 2 * 385), (128, 128, 128))
    for i in range(TOTAL):
        sh.paste(Image.open(f"{OUT}/{SLUG}-{i + 1}.jpg").resize((300, 375)), ((i % 4) * 310, (i // 4) * 385))
    sh.save(f"{OUT}/sheet.png")
