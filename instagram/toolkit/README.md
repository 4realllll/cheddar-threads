# Toolkit: как собираются рилсы и карусели Чеддера

Код, которым делались публикации вручную (ноябрь 2026). Запускать из папки `toolkit/`. Нужны: Python 3, Pillow, NumPy, ffmpeg (если ffmpeg нет в окружении: `pip install imageio-ffmpeg` и брать путь из `imageio_ffmpeg.get_ffmpeg_exe()`).

## Файлы
- `render.py` — основа: размеры 1080×1920, 30 fps, фирменные цвета (`YEL`, `CREAM`, `SAND`, `DARK`, `NAVY`, `PINK`), шрифты `font("Black"|"Bold"|"SemiBold"|"Medium", size)`, анимации `ease_out`, `ease_back`, `paste_scaled`, `paste_sq` (сплющивание), `alive(...)` — живой Чеддер (прыжок, приземление, дыхание, покачивание), `render(name, frame_fn, dur)` — рендер сцены в mp4.
- `sfx.py` — звуки Чеддера (`hi`, `oy`, `giggle`, `hmm`, `aha`, `sleepy`, `chatter`) и предметов (`phone_buzz`, `msg_tone`, `tick`, `whoosh`, `ding`, `chime`, `dun`), `mix(events, dur, wav)`, `mux(video, wav, out)`.
- `posts.py`, `pay_reminders.py` — помощники для каруселей 1080×1350: `canvas`, `left`, `wrap`, `page_dots`, `card`.
- `poses/*.webp` — позы Чеддера без фона (WebP с прозрачностью, в исходном размере — масштабы в коде рассчитаны на него): `think`, `laugh`, `shock`, `hide`, `detective`, `detective_tablet`, `point`, `wave`, `celebrate`, `sleep` (`sleep` не ставить на жёлтый фон). `mascot.webp` — исходная картинка (на тёмном фоне видно жёлтый круг — лучше брать позы).
- `fonts/` — Inter Display Black/Bold/SemiBold/Medium (лицензия OFL). Если пропали — скачать `InterDisplay-*.otf` из релиза https://github.com/rsms/inter.
- `assets/cheddar_shablony_roditelyam.pdf` — PDF для кодового слова «Сыр»; `assets/make_pdf.py` пересобирает его (нужен шрифт Carlito).

## Лучшие примеры (по ним равняться)
- `examples/night_msg.py` — «23:00, сообщения от мамы»: эталон формулы (обращение + реальная деталь + движение с 0 с, Чеддер-реакция, вопрос «да/нет»).
- `examples/plan_reality.py` — «План на день vs реальность»: лучший досмотр (63%).
- `examples/pay_vote.py` — голосование цифрой с шуточным 4-м вариантом от Чеддера.
- `examples/hw_carousel.py` — карусель-польза с позами, переносами и финалом про «Сыр».
Остальные (`understood.py`, `results.py`, `sketch_8vs20.py`, `parents_msgs.py`) — рабочие, но формат слабее, см. таблицу в `docs/rules-instagram.md`.

## Запуск
```
cd toolkit
python3 examples/night_msg.py preview   # контактный лист кадров → nm_prev.png, посмотреть глазами
python3 examples/night_msg.py full      # mp4 без звука
python3 -c "import sfx; ..."            # собрать звук по событиям сцены и mux
python3 examples/hw_carousel.py         # слайды → post06/
```
Звук каждой сцены собирается отдельно: список событий `(секунда, звук)` под действия в кадре → `sfx.mix` → `sfx.mux`. Пример событий для `night_msg`: вибрация+тон на каждое уведомление (0.25, 1.2, 1.9, 2.5), `oy` на пробуждение (2.62), `hmm` (4.4), `ding` (4.58).
