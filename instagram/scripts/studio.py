"""Render one unused editorial scene, never wrap the catalog."""
import math, struct, wave, subprocess, sys, os, json, tempfile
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

def validate():
 seen=set()
 for i in range(len(episodes)):
  select(i)
  assert caption not in seen
  seen.add(caption)
  for n in (0,47,114,200):frame(n)
 print(len(seen),'captions and layouts OK')
if '--test' in sys.argv:
 validate()
 sys.exit()
now=datetime.now(timezone(timedelta(hours=3)))
preview='--preview' in sys.argv
if preview:now=datetime(2030,1,7,17,tzinfo=now.tzinfo)
day=str(now.date())
if now.weekday() not in (0,3) or not 11<=now.hour<21 or Path('PAUSE').exists():sys.exit()
folders=['published','queue','held','failed','skipped']
records=[json.loads(f.read_text()) for folder in folders for f in Path(folder).glob('*.json')]
if not preview and any(r.get('publish_at','').startswith(day) or r.get('published_at','').startswith(day) for r in records) or list(Path('queue').glob('*.json')):sys.exit()
used={r.get('episode') for r in records}
index=next((i for i in range(len(episodes)) if i not in used),None)
if index is None:raise SystemExit('Editorial catalog exhausted; do not recycle')
select(index)
name=day+'-studio-'+str(index)
video='media/'+name+'.mp4'
cover='media/'+name+'.jpg'
Path('media').mkdir(exist_ok=True)
Path('queue').mkdir(exist_ok=True)
with wave.open('cue.wav','wb') as w:
 w.setparams((1,2,48000,0,'NONE',''))
 b=bytearray(9*48000*2)
 for start,hz,length,slide in [(0,128,.22,-30),(.52,535,.22,-235),(2.72,920,.23,-420),(2.97,610,.14,-180),(5.72,880,.33,0),(5.89,1320,.39,0),(6.6,680,.1,140),(6.75,762,.12,120)]:
  for n in range(int(length*48000)):
   t=n/48000;j=2*(round(start*48000)+n)
   val=math.sin(2*math.pi*t*(hz+slide*t/length/2))*min(1,t*80)*(1-t/length)**1.6
   struct.pack_into('<h',b,j,struct.unpack_from('<h',b,j)[0]+int(val*9000))
 w.writeframes(b)

frame(47).save(cover,quality=95)
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[ff,'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','cue.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','128k',video]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
 for n in range(270):p.stdin.write(frame(n).tobytes())
 p.stdin.close()
 if p.wait():raise SystemExit('Encoding failed')
Path('cue.wav').unlink()
subprocess.run([ff,'-v','error','-xerror','-i',video,'-map','0:v','-map','0:a','-f','null','-'],check=True)
out=dict(type='reel',video=video,cover=cover,caption=caption,episode=index,publish_at=day+'T20:30:00+03:00')
if preview:
 print('Preview decoded with video and audio')
 sys.exit()
Path('queue/'+name+'.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
