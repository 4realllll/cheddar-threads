# Instagram @cheddar_check — автопилот

Рядом с Threads, в том же репозитории. Сервер с ботом в схеме не участвует.

## Как это работает
- **Задача Claude «Instagram Чеддер: контент»** (каждый день ~12:00 МСК) придумывает тему, рендерит рилс (и карусель по вт/чт) кодом из `toolkit/` и проверяет кадры глазами. Затем кладёт файлы в `media/`, а описание в `queue/ГГГГ-ММ-ДД-<slug>.json`, и делает push.
- **`ig-publish.yml`** каждые 15 минут публикует из `queue/` всё, у чего наступил `publish_at`, и переносит файл в `published/` с `media_id` и ссылкой. Ошибка → письмо от GitHub + Issue.
- **`ig-insights.yml`** (06:03 МСК) собирает статистику за 30 дней в `stats/latest.md`, `stats/media.csv` и `stats/followers.csv`.
- **`ig-comments.yml`** (каждый час 8:41–23:41) обрабатывает комментарии:
  - отправляет ответы из `replies/outbox/`;
  - на «Сыр» отвечает под комментарием и присылает PDF в личку;
  - остальные складывает в `replies/inbox.md`.
- **Задача Claude «Instagram Чеддер: ответы»** (10:00 и 19:00) отвечает на комментарии из inbox.
- **Задача Claude «Instagram Чеддер: неделя»** (пн 10:00) делает разбор и шлёт сводку Никите.
- **`ig-refresh-token.yml`** продлевает токен 1-го и 15-го числа.

## Файлы
- `docs/rules-instagram.md` — правила контента. Общие правила Чеддера лежат в корне: `rules.md`, `functions.md`. План публикаций всех площадок — `week.md` в корне.
- `docs/setup-meta.md` — настройка Meta и секретов (один раз).
- `strategy.md` — план, гипотезы и журнал выводов.
- `log.md` — журнал публикаций автопилота.
- `toolkit/` — рендер: `render.py`, `sfx.py`, примеры сцен в `examples/`, позы, шрифты. См. `toolkit/README.md`.
- `stats/status.md` — `not_configured`, пока нет токена; после настройки — `ok`.

## Управление
- **Пауза:** создать файл `instagram/PAUSE` (через GitHub: Add file → Create new file). Удалить — публикации продолжатся.
- **Отменить публикацию:** удалить её json из `queue/`.
- **Вручную:** положить json в `queue/` по образцу ниже или запустить workflow кнопкой Run workflow.

```json
{"type": "reel", "publish_at": "2026-12-02T21:00:00+03:00",
 "caption": "…", "video": "media/2026-12-02-night.mp4", "cover": "media/2026-12-02-night.jpg",
 "topic": "…", "hypothesis": "H1"}
```
Для карусели: `"type": "carousel", "images": ["media/….jpg", …]` (2–10 JPEG 1080×1350).
