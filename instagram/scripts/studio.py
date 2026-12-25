"""Render one unused editorial scene, never wrap the catalog."""
import math, subprocess, sys, os, json, tempfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def font(s,w='Black'):return ImageFont.truetype('toolkit/fonts/InterDisplay-'+w+'.otf',s)
stories=[line.split('|') for line in """«Я сегодня без|тетради…»|«Зато с прошлого|урока всё помню!»|Проверим?|С чего начнёте?|Сразу с задачи|или с пересказа?
«Можно сегодня|без домашки?»|«Я уже сделал|её на перемене»|Вот это ход!|Как у вас?|Проверите сейчас|или после урока?
«У меня камера|не работает»|В кадре хвост.|Камера работает.|Кот в эфире|А вы как?|Знакомитесь|или ведёте урок?
«Я тут кое-что|подчеркнул»|Вся страница|стала жёлтой.|Мы одного цвета|Что выделить?|Одно слово|или одну мысль?
«А можно я сам|объясню?»|Теперь я ученик.|И у меня вопрос!|Меняемся?|Кто за?|Отдадите ученику|пять минут урока?
«Я на секунду|за водой»|Вернулся с чаем.|И с чайником.|Перерыв?|А у вас?|Чай на занятии|или только после?
«Это черновик,|не смотрите»|А там три разных|способа решения!|Вот так клад!|Что делать?|Разобрали все три|или один лучший?
«Я не успел|дописать…»|«…список вопросов|к уроку»|Мой план ждёт|Что первым?|Ваш план|или его вопросы?
«Можно отвечать|рисунком?»|Один рисунок.|И всё понятно.|Вешаю в рамку|А вы как?|Рисунок зачтёте|без пояснений?
«Я придумал|свой пример»|Теперь над ним|думаем вдвоём.|Мой ход|Как быть?|Дать подсказку|или взять паузу?
«А что будет|на следующем?»|До конца этого|ещё 43 минуты.|Без спойлеров|Или можно?|Расскажете сейчас|или в конце?
«Я всё повторил|вслух!»|«Младший брат|теперь тоже знает»|Два ученика?|Ваш ответ|Кому объясняли|тему в детстве?
«Я запишу это|для себя»|На полях: «Тут|не спеши!!!»|Три восклицания|А у вас?|Что пишете себе|на полях?
«Я вроде понял,|но не уверен»|«Можно ещё раз,|но я объясню?»|Мой карандаш|уже отдыхает|Слушаете до конца|или поправляете?
«А где ошибка?»|«Нашёл!»|Я даже не успел|открыть рот.|Молчу дальше|Сколько ждать?|Пять секунд|или все десять?
«Я готов начать|пораньше»|А я ещё на уроке.|На предыдущем.|Время летит|Как у вас?|Есть окно между|занятиями?""".splitlines()]
questions=[line.split('|') for line in """проверить домашку|найти одну удачу|исправить ошибку
начать знакомство|с любимой темы|с трудной темы
повторить тему|нарисовать схему|придумать пример
дать подсказку|задать вопрос|показать шаг
подвести итоги|назвать открытие|задать вопрос
выбрать задание|бросить кубик|дать два на выбор
снять напряжение|сделать паузу|вспомнить шутку
запомнить правило|сочинить стишок|придумать образ
проверить себя|сверить с ответом|объяснить другу
разобрать ошибку|найти её самому|получить намёк
вспомнить урок|по одной картинке|по трём словам
объяснить идею|на пальцах|на рисунке
отметить прогресс|сравнить тетради|повторить тест
начать после паузы|со старой задачи|с чистого листа
оживить занятие|поменяться ролями|устроить блиц
закрепить навык|трижды за урок|по разу в день
пересказать тему|за одну минуту|в трёх фразах
справиться с ДЗ|начать с лёгкого|сначала сложное
закончить урок|похвалить за шаг|обсудить планы
оценить сложность|показать жестом|поставить балл
проверить догадку|искать пример|искать исключение
разобрать текст|сначала заголовок|сразу весь текст
дать обратную связь|сразу по ходу|в конце занятия
найти мотивацию|маленькая цель|большая мечта
войти в ритм|короткая разминка|сразу к задаче
начать обсуждение|спросить мнение|предложить спор
разбудить интерес|сначала загадка|сначала история
разобрать задачу|сделать набросок|выписать данные
спасти пять минут|блиц по теме|вопрос учителю
организовать записи|одна тетрадь|папка с листами
повторить термины|карточки|игра в ассоциации
помочь с ответом|дать время|начать фразу
собрать вопросы|анонимная записка|устный круг
разобрать пример|по шагам|от ответа назад
обсудить оценку|что получилось|где было трудно
завершить раздел|мини-проект|короткий тест""".splitlines()]
episodes=[]
for i,q in enumerate(questions):
 if i<len(stories): episodes.append(('scene',stories[i]))
 episodes.append(('vote',q))
navy='#2C3A5E'
cream='#FEFAF2'
def select(i):
 global poses,lines,caption,vote
 mode,b=episodes[i]
 vote=mode=='vote'
 if vote:
  topic,a,c=b
  lines=[('Репетиторы,','как лучше?','ЗАДАЧА УРОКА','Нужно',topic),('У меня','два варианта','ВЫБИРАЕМ ОДИН','1. '+a,'2. '+c),('А у вас?','Есть третий?','','Первый, второй','или свой?')]
  caption=f'Как лучше {topic}? Я записал два варианта. Первый — {a}. Второй — {c}. Какой выберете вы?'
  names=['detective','point','wave']
 else:
  lines=[('Репетиторы,','знакомо?','НА УРОКЕ',*b[:2]),('И тут…',b[4],'ЧЕРЕЗ СЕКУНДУ',*b[2:4]),('Ваш ход',b[5],'',*b[6:])]
  caption=' '.join(b[:4])+'\n\n'+' '.join(b[6:])
  names=['think','shock','laugh'] if i%4==0 else ['wave','think','point']
 poses=[Image.open('toolkit/poses/'+name+'.webp').convert('RGBA') for name in names]
 for p in poses:p.thumbnail((594,600),Image.Resampling.LANCZOS)
def frame(i):
 t=i/30
 k=int(i>=81)+int(i>=171)
 u=t-[0,2.7,5.7][k]
 a=Image.new('RGB',(1080,1920),'#FEC13B' if not vote or k!=1 else '#FDCF89')
 d=ImageDraw.Draw(a)
 def txt(y,s,size,col=navy,w='Black',x=510):
  ft=font(size,w)
  while d.textlength(s,font=ft)>=858 and size>44:
   size-=2
   ft=font(size,w)
  assert d.textlength(s,font=ft)<875,s
  d.text((x,y),s,font=ft,anchor='mm',fill=col)
 h1,h2,tag,first,last=lines[k]
 txt(331,h1,93)
 txt(438,h2,98)
 dx=int(14*math.sin(64*u)*max(0,1-u*2.7)) if k==0 else 0
 x=510+dx
 d.rounded_rectangle((x-432,563,x+432,876),54,navy)
 d.rounded_rectangle((x-432,548,x+432,860),54,cream)
 if tag:txt(615,tag,39,navy,'Bold',x)
 txt(710 if tag else 645,first,74,'#271F1F','Bold',x)
 txt(795 if tag else 750,last,74,'#271F1F','Bold',x)
 v=max(0,u-(.5 if k==0 else 0))
 if v:
  jump=round(70*math.sin(min(1,v/.42)*math.pi)+9*math.sin(v*7))
  y=970-jump+int(780*max(0,1-v/.32)**3)
  d.ellipse((306,1536,714,1584),'#E8A32E')
  a.paste(poses[k],(510-poses[k].width//2,y),poses[k])
 return a

# Non-Reel days: the same brand, evergreen teaching notes, no adverts.
carousels = [
 ("Урок перед праздником", "Не превращайте праздник в контрольную", [
  ("Одна цель", "Выберите то, что хочется закрепить до каникул. Остальное можно отложить."),
  ("Знакомое с новым", "Пусть ученик решит привычную задачу в неожиданном праздничном контексте."),
  ("Свободный финал", "Оставьте пять минут для вопросов или выбора любимого задания.")]),
 ("Домашка на каникулах", "Три решения вместо длинного списка", [
  ("Минимум", "Дайте одно короткое задание, которое действительно нужно, а не целую пачку."),
  ("Выбор", "Предложите два формата: например, придумать свой пример или объяснить готовый."),
  ("Договорённость", "Уточните, когда вернётесь к работе. Не просите отчёт каждый день.")]),
 ("Ученик молчит", "Как дать время на ответ", [
  ("Не спешите", "Досчитайте про себя до пяти после вопроса. Не отвечайте за ученика."),
  ("Уточните вопрос", "Если тишина остаётся, вместо повторения той же фразы упростите её."),
  ("Дайте опору", "Предложите начало ответа, но оставьте место для самостоятельной мысли.")]),
 ("После ошибки", "Что сказать вместо «нет»", [
  ("Найдите верное", "Назовите тот шаг, который уже получился."),
  ("Укажите место", "Попросите сравнить два соседних шага, не называя готовый ответ."),
  ("Дайте второй ход", "Позвольте исправить ответ и объяснить, что изменилось.")]),
 ("Перед Новым годом", "Подведение итогов без оценки", [
  ("Пример из прошлого", "Найдите задачу, которая раньше вызывала трудность."),
  ("Заметный шаг", "Попросите ученика назвать то, что сейчас стало проще."),
  ("Новая цель", "Выберите вместе один навык для начала января.")]),
 ("Первое занятие января", "Мягко вернуться к работе", [
  ("Без допроса", "Не начинайте с длинного списка того, что ученик забыл."),
  ("Один знакомый шаг", "Дайте небольшую задачу с понятным условием."),
  ("Новый ориентир", "По ответу решите, что повторить, а что уже можно не трогать.")]),
 ("Задание слишком лёгкое", "Как добавить глубину", [
  ("Почему?", "Попросите объяснить выбор способа, а не только назвать ответ."),
  ("Что изменится?", "Поменяйте одно условие и сравните результат."),
  ("Свой пример", "Пусть ученик составит похожую задачу и проверит вас.")]),
 ("Обратная связь", "Три фразы по делу", [
  ("Конкретика", "Вместо «молодец» назовите один удачный шаг."),
  ("Одна поправка", "Выберите самое важное изменение, не перечисляйте все недочёты."),
  ("Следующее действие", "Договоритесь, что ученик попробует прямо сейчас.")]),
 ("Не хватает времени", "Как закончить занятие", [
  ("Выберите главное", "Не пытайтесь пройти оставшиеся задания в ускоренном темпе."),
  ("Сформулируйте итог", "Ученик называет одно открытие или правило своими словами."),
  ("Продолжим здесь", "Отметьте место, с которого начнёте в следующий раз.")]),
 ("Ученик просит подсказку", "Три ступени помощи", [
  ("Место", "Попросите показать часть задания, на которой возникла трудность."),
  ("Направление", "Напомните подходящий инструмент или правило, не весь алгоритм."),
  ("Один шаг", "Вместе сделайте первый ход, остальное оставьте ученику.")]),
 ("Сложный вопрос", "Что делать, если не знаете", [
  ("Честный ответ", "Не угадывайте и не придумывайте объяснение на лету."),
  ("Путь проверки", "Определите, какой источник или пример поможет разобраться."),
  ("Вернитесь к вопросу", "Запишите его и начинайте следующую встречу с ответа.")]),
 ("Ученик спешит", "Как вернуть внимание", [
  ("Чтение условия", "Попросите выделить слова, от которых зависит решение."),
  ("Самопроверка", "Предложите проверить результат другим способом."),
  ("Объяснение", "Пусть ученик назовёт шаг, на котором легче всего ошибиться.")]),
 ("Разговор с родителем", "Сообщение без общих фраз", [
  ("Факт", "Назовите, какую задачу или навык ученик освоил на занятии."),
  ("Трудность", "Опишите одну конкретную трудность без ярлыков."),
  ("План", "Коротко напишите, над чем будете работать дальше.")]),
 ("План на урок", "Оставьте место неожиданному", [
  ("Основа", "Запланируйте одну ключевую цель, без которой урок не состоится."),
  ("Резерв", "Подготовьте короткое задание на случай, если останется время."),
  ("Гибкость", "Если возник важный вопрос, измените последовательность, а не цель.")]),
 ("Свой пример ученика", "Как проверить понимание", [
  ("Предложите тему", "Пусть ученик сам придумает пример к знакомому правилу."),
  ("Проверьте границы", "Спросите, когда правило уже не сработает."),
  ("Объясните выбор", "Попросите рассказать, почему пример подходит.")]),
 ("Пауза на уроке", "Как не бояться тишины", [
  ("Чёткая задача", "Сначала уточните, что именно нужно обдумать."),
  ("Время для мысли", "Дайте короткую паузу без новых инструкций."),
  ("Сравнение", "Предложите озвучить ход мысли, даже если ответ ещё не готов.")]),
]
def carousel_frames(index):
 title, subtitle, tips = carousels[index]
 bg='#FEC13B'; light='#FEFAF2'; ink='#2C3A5E'
 def para(d, text, y, size, color, weight='Black', width=900, max_rows=5):
  for sz in range(size,39,-2):
   f=font(sz,weight); rows=['']
   words=text.split()
   for word in words:
    trial=(rows[-1]+' '+word).strip()
    if rows[-1] and d.textlength(trial,font=f)>width:rows.append(word)
    else:rows[-1]=trial
   if len(rows)<=max_rows and max(d.textlength(row,font=f) for row in rows)<=width:break
  assert len(rows)<=max_rows and all(d.textlength(row,font=f)<=width for row in rows)
  for row in rows:
   d.text((85,y),row,font=f,fill=color); y+=sz+13
  return y
 def mascot(img, pose, maxw, maxh, bottom=1230):
  p=Image.open('toolkit/poses/'+pose+'.webp').convert('RGBA')
  p.thumbnail((maxw,maxh),Image.Resampling.LANCZOS)
  img.paste(p,(540-p.width//2,bottom-p.height),p)
 def base(color, num):
  im=Image.new('RGB',(1080,1350),color); d=ImageDraw.Draw(im)
  d.text((85,62),'ЗАМЕТКИ ЧЕДДЕРА',font=font(30,'Bold'),fill=ink if color!=ink else light)
  d.text((990,67),f'{num}/5',font=font(30,'Bold'),fill=ink if color!=ink else light,anchor='ra')
  return im,d
 im,d=base(bg,1)
 y=para(d,title,155,100,ink,max_rows=3)+30
 y=para(d,subtitle,y,61,ink,'Bold',max_rows=3)
 assert y<780
 mascot(im,'think',570, max(240,1180-y-40),1190)
 d.text((85,1260),'листайте →',font=font(33,'Bold'),fill=ink)
 yield im
 for k,(heading,body) in enumerate(tips,1):
  im,d=base(light if k%2 else '#FDCF89',k+1)
  d.rounded_rectangle((85,157,995,252),30,fill=ink)
  d.text((126,205),f'ШАГ {k}',font=font(42,'Bold'),fill=light,anchor='lm')
  y=para(d,heading,310,78,ink,max_rows=3)+37
  y=para(d,body,y,56,'#271F1F','SemiBold',max_rows=5)
  assert y<1010
  mascot(im,('point','detective','celebrate')[k-1],440,max(130,1235-y-28),1235)
  yield im
 im,d=base(ink,5)
 y=para(d,'Как у вас?',185,110,light,max_rows=2)+55
 y=para(d,'Какой из трёх шагов вы бы попробовали первым?',y,65,light,'Bold',max_rows=4)
 assert y<800
 mascot(im,'wave',510, max(230,1240-y-50),1240)
 yield im
def make_carousel(day, index):
 title, subtitle, tips=carousels[index]
 name=day+'-notes-'+str(index)
 imgs=[]
 for n,im in enumerate(carousel_frames(index),1):
  path='media/'+name+'-'+str(n)+'.jpg'
  im.save(path,quality=92,optimize=True)
  imgs.append(path)
 caption=title+'. '+subtitle+'.\n\n'+ '\n'.join(f'{i}. {h}: {b}' for i,(h,b) in enumerate(tips,1))+'\n\nКакой шаг вы бы попробовали первым?\n#репетитор #репетиторство #репетиторонлайн #частныйпреподаватель #советырепетитору'
 return name,dict(type='carousel',images=imgs,caption=caption,carousel_episode=index,publish_at=day+'T13:30:00+03:00')


def plan_slots(now, records):
 start=datetime(2026,12,26).date()
 seen={(r.get('publish_at','')[:10],r.get('type')) for r in records}
 seen|={(r.get('published_at','')[:10],r.get('type')) for r in records}
 # Recover today's releases only in the named windows; otherwise prepare tomorrow.
 days=[now.date()]
 if now.hour>=15:days.append(now.date()+timedelta(days=1))
 for d in days:
  if d<start:continue
  slots=[]
  for kind,closing_hour in [('carousel',16),('reel',23)]:
   if d==now.date() and now.hour>=closing_hour:continue
   if (str(d),kind) not in seen:slots.append((str(d),kind))
  if slots:return slots
 return []

def validate():
 seen=set()
 for i in range(len(episodes)):
  select(i)
  assert caption not in seen
  seen.add(caption)
  for n in (0,47,114,200):frame(n)
 for i in range(len(carousels)):
  assert all(im.size==(1080,1350) for im in carousel_frames(i))
 print(len(seen),'Reels and',len(carousels),'carousel layouts OK')
def validate_plan():
 msk=timezone(timedelta(hours=3))
 assert plan_slots(datetime(2026,12,25,21,tzinfo=msk),[])==[('2026-12-26','carousel'),('2026-12-26','reel')]
 assert plan_slots(datetime(2026,12,26,9,tzinfo=msk),[{'publish_at':'2026-12-26T13:30:00+03:00','type':'carousel'}])==[('2026-12-26','reel')]
 assert plan_slots(datetime(2026,12,26,21,tzinfo=msk),[{'publish_at':'2026-12-26T20:30:00+03:00','type':'reel'}])==[('2026-12-27','carousel'),('2026-12-27','reel')]
if '--test' in sys.argv:
 validate()
 validate_plan()
 sys.exit()
now=datetime.now(timezone(timedelta(hours=3)))
preview='--preview' in sys.argv
if preview:now=datetime(2030,1,7,17,tzinfo=now.tzinfo)
def make_reel(day, records, preview=False):
 used={r.get('episode') for r in records}
 index=next((i for i in range(len(episodes)) if i not in used),None)
 if index is None:raise SystemExit('Editorial catalog exhausted; do not recycle')
 select(index)
 name=day+'-studio-'+str(index)
 video='media/'+name+'.mp4'
 cover='media/'+name+'.jpg'
 Path('media').mkdir(exist_ok=True)
 Path('queue').mkdir(exist_ok=True)
 frame(47).save(cover,quality=95)
 import imageio_ffmpeg
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 cmd=[ff,'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','media/2026-12-23-five-points.mp4','-map','0:v:0','-map','1:a:0?','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','128k','-t','9',video]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
  for n in range(270):p.stdin.write(frame(n).tobytes())
  p.stdin.close()
  if p.wait():raise SystemExit('Encoding failed')
 subprocess.run([ff,'-v','error','-xerror','-i',video,'-map','0:v','-map','0:a?','-f','null','-'],check=True)
 out=dict(type='reel',video=video,cover=cover,caption=caption,episode=index,publish_at=day+'T20:30:00+03:00')
 if preview:
  print('Preview decoded successfully')
 else:
  Path('queue/'+name+'.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 return out

# Daily feed: two distinct items, carousel 13:30 and Reels 20:30 Moscow.
if Path('PAUSE').exists():sys.exit()
folders=['published','queue','held','failed','skipped']
records=[json.loads(f.read_text()) for folder in folders for f in Path(folder).glob('*.json')]
if not preview and (list(Path('held').glob('*.json')) or list(Path('failed').glob('*.json'))):
 sys.exit()
if preview:
 make_reel(str(now.date()),records,True)
 sys.exit()
slots=plan_slots(now,records)
Path('media').mkdir(exist_ok=True)
Path('queue').mkdir(exist_ok=True)
for day,kind in slots:
 if kind=='carousel':
  used={r.get('carousel_episode') for r in records}
  index=next((i for i in range(len(carousels)) if i not in used),None)
  if index is None:raise SystemExit('Carousel bank exhausted; do not recycle')
  name,out=make_carousel(day,index)
  Path('queue/'+name+'.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 else:
  out=make_reel(day,records)
 records.append(out)
