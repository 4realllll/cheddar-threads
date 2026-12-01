# Настройка Instagram для автопилота (делает Никита, ~15 минут)

Пока этого нет, всё работает вхолостую: задачи Claude видят в `instagram/stats/status.md` строку `not_configured` и ничего не публикуют, письма об ошибках не приходят.

Интерфейс Meta периодически меняется, названия кнопок могут немного отличаться.

## 1. Приложение Meta
1. Зайдите на developers.facebook.com → **My Apps** → **Create app**.
2. Сценарий (use case): **Manage messaging & content on Instagram** (или «Instagram API»). Если спросит тип — **Business**. Название любое, например `cheddar-autopilot`.
3. В приложении откройте **Instagram → API setup with Instagram login** (Настройка API со входом через Instagram).

## 2. Токен
1. В блоке **Generate access tokens** нажмите **Add account** и войдите в @cheddar_check.
2. Разрешите всё, что попросит. Нужны: публикация контента, статистика, комментарии, сообщения (`instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_insights`, `instagram_business_manage_comments`, `instagram_business_manage_messages`).
3. Нажмите **Generate token** напротив аккаунта и скопируйте токен. Он сразу долгий, на 60 дней. Продлевать его будет GitHub сам, 1-го и 15-го числа.
4. Рядом с аккаунтом указан числовой ID. Он пригодится, но не обязателен.

Если Meta попросит сделать аккаунт тестировщиком: **App roles → Roles → Add people → Instagram Tester → cheddar_check**. Затем в Instagram примите приглашение: Настройки → Приложения и сайты → Приглашения тестировщика.

Приложение может оставаться в режиме разработки (Development): мы публикуем только в свой аккаунт.

## 3. Разрешить доступ к сообщениям (для PDF по слову «Сыр»)
В приложении Instagram: **Настройки → Сообщения и ответы на истории → Управление сообщениями → Подключённые инструменты → Разрешить доступ к сообщениям** — включить.

## 4. Секреты в GitHub
Репозиторий `4realllll/cheddar-threads` → **Settings → Secrets and variables → Actions → New repository secret**:
- `IG_TOKEN` — токен из шага 2 (обязательно);
- `IG_USER_ID` — числовой ID из шага 2 (необязательно, скрипт узнает его сам).

`GH_PAT` уже используется для Threads. Если он есть и у него право *Secrets: read and write* на этот репозиторий, продление токена Instagram тоже будет обновлять секрет само.

## 5. GitHub Pages (рекомендуется)
**Settings → Pages → Source: Deploy from a branch → Branch: main, папка / (root) → Save.**
Через Pages Instagram надёжнее скачивает видео. Без Pages скрипт попробует raw.githubusercontent.com, это тоже может сработать.

## 6. Проверка
1. **Actions → «Instagram — статистика» → Run workflow.** Через минуту в `instagram/stats/latest.md` появятся ваши ролики с цифрами, а в `instagram/stats/status.md` — `ok`.
2. С другого аккаунта напишите «Сыр» под любой публикацией → **Actions → «Instagram — комментарии» → Run workflow** (или подождите до следующего часа). Под комментарием появится «Отправил!», в личке — PDF.
3. Первую публикацию задача «Instagram Чеддер: контент» сделает сама: в очередь в 12:00, выход в 21:00.

Если что-то упало, GitHub пришлёт письмо, а в Issues появится «Instagram: ошибка публикации».
