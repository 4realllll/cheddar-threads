import os
from render import *

OUT = "post01"; os.makedirs(OUT, exist_ok=True)
SW, SH = 1080, 1350
GREY = (110, 95, 90)

SHADE = {}
def canvas(bg, w=SW, h=SH):
    img = Image.new("RGBA", (w, h), bg + (255,)); d = ImageDraw.Draw(img)
    d.shade = tuple(int(c * 0.86) for c in bg); return img, d

def left(d, x, y, s, f, fill, spacing=14):
    for ln in s.split("\n"):
        d.text((x, y), ln, font=f, fill=fill); y += f.size + spacing
    return y

def page_dots(d, k, n, y, w=SW, on=DARK, off=None):
    off = off or d.shade
    x0 = w / 2 - (n - 1) * 14
    for i in range(n):
        r = 8 if i == k else 6
        d.ellipse((x0 + i * 28 - r, y - r, x0 + i * 28 + r, y + r), fill=on if i == k else off)

def m_at(img, cx, by, scale, rot=0):
    paste_sq(img, MASCOT, cx, by, scale, 1, 1, rot)

def card(d, x, y, w, h, title, body, tag=None, fill=WHITE):
    d.rounded_rectangle((x, y + 6, x + w, y + h + 6), 36, fill=d.shade)
    d.rounded_rectangle((x, y, x + w, y + h), 36, fill=fill)
    tx = x + 40
    if tag:
        tf = font("Bold", 32); tw = d.textbbox((0, 0), tag, font=tf)[2]
        d.rounded_rectangle((x + w - tw - 76, y + 30, x + w - 36, y + 80), 25, fill=YEL)
        d.text((x + w - tw / 2 - 56, y + 55), tag, font=tf, fill=DARK, anchor="mm")
    d.text((tx, y + 34), title, font=font("Black", 48), fill=DARK)
    left(d, tx, y + 100, body, font("Medium", 38), GREY, spacing=10)

# ---------- carousel ----------
N = 5
def s1():
    img, d = canvas(YEL)
    left(d, 80, 120, "Вы попали\nв норку\nЧеддера", font("Black", 128), DARK, spacing=6)
    m_at(img, 690, 1300, 0.68, 4)
    d.text((80, 1240), "листайте →", font=font("Bold", 40), fill=NAVY)
    return img

def s2():
    img, d = canvas(CREAM)
    left(d, 80, 110, "Кто я", font("Black", 96), DARK)
    y = 290
    for t in ["Мышь. В очках. Обожаю порядок.",
              "Работаю у репетиторов:\nсчитаю занятия, переносы\nи кто сколько оплатил.",
              "Не помню только, куда\nположил свой сыр."]:
        d.ellipse((80, y + 14, 112, y + 46), fill=YEL)
        y = left(d, 140, y, t, font("Bold", 54), DARK, spacing=10) + 44
    m_at(img, 880, 1290, 0.3, -6)
    page_dots(d, 1, N, 1290)
    return img

def s3():
    img, d = canvas(CREAM)
    left(d, 80, 100, "Что здесь будет", font("Black", 88), DARK)
    rows = [("Споры в учительской", "Голосуем по средам, итоги\nв пятницу", "СР · ПТ"),
            ("Шпаргалки", "Шаблоны сообщений, чек-листы —\nсохраняйте", "ВТ · ЧТ"),
            ("То, что хочется\nпереслать коллеге", "Мемы из жизни репетитора", "ПН"),
            ("Сериал «Где мой сыр?»", "Расследование века", "СКОРО")]
    y = 270
    for t, b, tag in rows:
        tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        h = 30 + (46 + 6) * (t.count("\n") + 1) + 6 + 44 * (b.count("\n") + 1) + 26
        d.rounded_rectangle((80, y + 6, 1000, y + h + 6), 36, fill=d.shade)
        d.rounded_rectangle((80, y, 1000, y + h), 36, fill=WHITE)
        tf = font("Bold", 30); tw = d.textbbox((0, 0), tag, font=tf)[2]
        d.rounded_rectangle((960 - tw - 40, y + 30, 960, y + 76), 23, fill=YEL)
        d.text((960 - tw / 2 - 20, y + 53), tag, font=tf, fill=DARK, anchor="mm")
        yy = left(d, 120, y + 30, t, font("Black", 46), DARK, spacing=6)
        left(d, 120, yy + 6, b, font("Medium", 36), GREY, spacing=8)
        y += h + 34
    page_dots(d, 2, N, 1300)
    return img

def s4():
    img, d = canvas(NAVY)
    left(d, 80, 120, "Вы по адресу, если…", font("Black", 76), CREAM)
    y = 300
    for t in ["хоть раз спорили с родителем,\nсколько осталось занятий",
              "узнавали про отмену\nза полчаса до урока",
              "вели учёт в тетради, таблице\nи в голове одновременно"]:
        check(d, 80, y + 6, 46, YEL, 9)
        y = left(d, 160, y, t, font("Bold", 52), CREAM, spacing=10) + 60
    left(d, 80, y + 10, "Частные репетиторы и небольшие\nшколы — добро пожаловать.", font("Medium", 42), SAND, spacing=10)
    page_dots(d, 3, N, 1290, on=YEL, off=(90, 104, 140))
    return img

def s5():
    img, d = canvas(YEL)
    text_c(d, 120, "С чего начнём?", font("Black", 96), DARK)
    text_c(d, 245, "Напишите цифру в комментариях", font("Bold", 46), NAVY)
    y = 360
    for n, t in [(1, "Переносы и отмены"), (2, "Оплаты и напоминания"), (3, "Общение с родителями")]:
        d.rounded_rectangle((110, y + 6, 970, y + 146), 40, fill=d.shade)
        d.rounded_rectangle((110, y, 970, y + 140), 40, fill=WHITE)
        d.ellipse((150, y + 26, 238, y + 114), fill=NAVY)
        d.text((194, y + 72), str(n), font=font("Black", 54), fill=WHITE, anchor="mm")
        d.text((270, y + 70), t, font=font("Black", 50), fill=DARK, anchor="lm")
        y += 170
    m_at(img, 540, 1335, 0.42)
    return img

# ---------- stories ----------
def story_bg(bg): return canvas(bg, W, H)

def st_hello():
    img, d = story_bg(YEL)
    text_c(d, 330, "Привет!\nЯ Чеддер", font("Black", 150), DARK, spacing=8)
    m_at(img, W / 2, 1450, 0.85)
    return img

def st_what():
    img, d = story_bg(CREAM)
    text_c(d, 260, "Что здесь\nпо дням недели", font("Black", 92), DARK, spacing=8)
    rows = [("ПН", "Мемы для коллег"), ("ВТ · ЧТ", "Шпаргалки"), ("СР", "Спор: голосуем"), ("ПТ", "Итоги спора")]
    y = 560
    for tag, t in rows:
        d.rounded_rectangle((90, y, 990, y + 150), 40, fill=WHITE)
        d.rounded_rectangle((120, y + 35, 330, y + 115), 40, fill=YEL)
        d.text((225, y + 75), tag, font=font("Black", 40), fill=DARK, anchor="mm")
        d.text((370, y + 75), t, font=font("Black", 52), fill=DARK, anchor="lm")
        y += 180
    m_at(img, 860, 1560, 0.3, -6)
    return img

def st_dm():
    img, d = story_bg(NAVY)
    text_c(d, 380, "Есть вопрос\nили тема для спора?", font("Black", 86), CREAM, spacing=10)
    text_c(d, 650, "Пишите в Директ.\nОтвечу быстрее, чем ученик\nскажет «я забыл тетрадь»", font("Bold", 56), SAND, spacing=14)
    m_at(img, W / 2, 1500, 0.6)
    return img

def st_q(q, a):
    img, d = story_bg(CREAM)
    d.rounded_rectangle((90, 290, 990, 290 + 150 + 76 * q.count("\n")), 44, fill=YEL)
    text_c(d, 330, q, font("Black", 64), DARK, spacing=10)
    y = 600
    text_c(d, y, a, font("Bold", 64), DARK, spacing=18)
    m_at(img, W / 2, 1620, 0.42)
    return img

# ---------- highlight covers ----------
def cover(kind):
    img, d = canvas(YEL, 1080, 1920)
    cx, cy = 540, 960
    if kind == "hello":
        paste_scaled(img, MASCOT, cx, cy, 0.62)
    elif kind == "faq":
        d.text((cx, cy), "?", font=font("Black", 520), fill=NAVY, anchor="mm")
    elif kind == "vote":
        for k, n in enumerate([1, 2, 3]):
            x = cx - 230 + k * 230
            d.ellipse((x - 95, cy - 95, x + 95, cy + 95), fill=NAVY)
            d.text((x, cy + 4), str(n), font=font("Black", 120), fill=YEL, anchor="mm")
    elif kind == "notes":
        d.rounded_rectangle((cx - 190, cy - 250, cx + 190, cy + 250), 40, fill=NAVY)
        d.rounded_rectangle((cx - 80, cy - 290, cx + 80, cy - 210), 20, fill=DARK)
        for k in range(3):
            y = cy - 110 + k * 110
            check(d, cx - 140, y - 30, 56, YEL, 12)
            d.rounded_rectangle((cx - 50, y - 12, cx + 140, y + 12), 12, fill=CREAM)
    return img

if __name__ == "__main__":
    for k, f in enumerate([s1, s2, s3, s4, s5], 1):
        f().convert("RGB").save(f"{OUT}/post01_slide{k}.jpg", quality=93)
    stories = [("hello", st_hello), ("what", st_what), ("dm", st_dm),
               ("faq1", lambda: st_q("Кто ведёт\nэтот блог?", "Я, Чеддер.\nА ещё мой человек:\nон помогает с монтажом,\nпотому что лапки.")),
               ("faq2", lambda: st_q("Чеддер\nнастоящий?", "Вполне. Живу в MAX\nи помогаю репетиторам\nвести учёт занятий.\n\nПодробности — по ссылке\nв шапке профиля.")),
               ("faq3", lambda: st_q("Можно предложить\nтему для спора?", "Нужно!\nПишите в комментарии\nили в Директ.\nЛучшие темы — в среду."))]
    for name, f in stories:
        f().convert("RGB").save(f"{OUT}/story_{name}.jpg", quality=93)
    for k, name in enumerate(["hello", "faq", "vote", "notes"], 1):
        cover(name).convert("RGB").save(f"{OUT}/cover_{k}_{name}.jpg", quality=93)
