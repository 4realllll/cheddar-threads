import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rl
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw
from templates_data import SECTIONS
import render as R

FD = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Body", FD + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("BodyB", FD + "Carlito-Bold.ttf"))
PW, PH = A4
YEL = (254/255, 193/255, 59/255); NAVY = (44/255, 58/255, 94/255); DARK = (39/255, 31/255, 31/255)
CREAM = (254/255, 250/255, 242/255); GREEN = (220/255, 248/255, 198/255); GREY = (0.43, 0.37, 0.35)

def title_img(text, size, col=R.DARK):
    f = R.font("Black", size)
    bb = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=f)
    im = Image.new("RGBA", (bb[2] + 10, bb[3] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), text, font=f, fill=col)
    return im

def wrap(text, font, size, maxw):
    words, lines, line = text.split(" "), [], ""
    for w in words:
        t = (line + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= maxw: line = t
        else: lines.append(line); line = w
    lines.append(line); return lines

c = rl.Canvas("assets/cheddar_shablony_roditelyam.pdf", pagesize=A4)
c.setTitle("15 шаблонов сообщений родителям — от Чеддера")
c.setAuthor("Чеддер, @cheddar_check")

# cover
c.setFillColorRGB(*YEL); c.rect(0, 0, PW, PH, fill=1, stroke=0)
t1 = title_img("15 шаблонов", 150); t2 = title_img("сообщений родителям", 92, R.NAVY)
c.drawImage(ImageReader(t1), 50, PH - 190, width=t1.width * 0.33, height=t1.height * 0.33, mask="auto")
c.drawImage(ImageReader(t2), 50, PH - 245, width=t2.width * 0.33, height=t2.height * 0.33, mask="auto")
c.setFillColorRGB(*DARK); c.setFont("Body", 15)
for k, l in enumerate(["Копируйте, подставляйте имя — и отправляйте.",
                       "Без канцелярита, без упрёков, по-человечески."]):
    c.drawString(52, PH - 285 - k * 20, l)
m = Image.open("poses/wave.webp")
mw = 300; mh = mw * m.height / m.width
c.drawImage(ImageReader(m), PW / 2 - mw / 2 + 60, 90, width=mw, height=mh, mask="auto")
c.setFont("BodyB", 12); c.setFillColorRGB(*NAVY)
c.drawString(52, 50, "Собрал Чеддер · @cheddar_check")
c.showPage()

# content
M = 50; BW = PW - 2 * M
y = PH - 60
num = 0
def new_page():
    global y
    c.setFillColorRGB(*CREAM); c.rect(0, 0, PW, PH, fill=1, stroke=0)
    c.setFont("Body", 9); c.setFillColorRGB(*GREY)
    c.drawRightString(PW - M, 30, "Шаблоны от Чеддера · @cheddar_check")
    y = PH - 60
new_page()
for sec, items in SECTIONS:
    if y < 200: c.showPage(); new_page()
    st = title_img(sec, 90)
    c.drawImage(ImageReader(st), M, y - 34, width=st.width * 0.3, height=st.height * 0.3, mask="auto")
    y -= 58
    for name, text in items:
        num += 1
        lines = wrap(text, "Body", 13, BW - 36)
        h = 34 + len(lines) * 18 + 14
        if y - h < 50: c.showPage(); new_page()
        c.setFillColorRGB(*NAVY); c.circle(M + 10, y - 9, 10, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1); c.setFont("BodyB", 11); c.drawCentredString(M + 10, y - 13, str(num))
        c.setFillColorRGB(*DARK); c.setFont("BodyB", 14); c.drawString(M + 28, y - 14, name)
        top = y - 26
        c.setFillColorRGB(*GREEN); c.roundRect(M, top - (len(lines) * 18 + 18), BW, len(lines) * 18 + 18, 10, fill=1, stroke=0)
        c.setFillColorRGB(*DARK); c.setFont("Body", 13)
        yy = top - 18
        for l in lines: c.drawString(M + 18, yy, l); yy -= 18
        y = top - (len(lines) * 18 + 18) - 22
print("y_end", y)
if y > 300:
    c.setFillColorRGB(*YEL); c.roundRect(M, 50, BW, 220, 16, fill=1, stroke=0)
    c.setFillColorRGB(*DARK); c.setFont("BodyB", 20); c.drawString(M + 24, 230, "Пригодилось?")
    c.setFont("Body", 14)
    c.drawString(M + 24, 205, "Перешлите коллеге, которому тоже")
    c.drawString(M + 24, 187, "надоело писать одно и то же с нуля.")
    c.setFont("BodyB", 13); c.setFillColorRGB(*NAVY); c.drawString(M + 24, 75, "Чеддер · @cheddar_check")
    lp = Image.open("poses/laugh.webp"); lw = 175; lh = lw * lp.height / lp.width
    c.drawImage(ImageReader(lp), PW - M - lw - 10, 58, width=lw, height=lh, mask="auto")
c.showPage()
c.save()
print("pages ok", num)
