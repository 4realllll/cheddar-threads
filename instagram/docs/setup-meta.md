# Настройка Instagram для автопилота (делает Никита)

Пока этого нет, всё работает вхолостую: задачи Claude видят в `instagram/stats/status.md` строку `not_configured` и ничего не публикуют.

С конца октября 2026 года Meta даёт новым приложениям только **«API setup with Unified login»** (старого «with Instagram login» больше нет). Код поддерживает оба варианта и сам определяет вид токена.

## 1. Приложение и конфигурация (Unified login)
1. developers.facebook.com → **My Apps** → приложение (оно должно быть привязано к бизнес-портфолио).
2. **Use cases → Manage messaging & content on Instagram → Customize → API setup with Unified login**.
3. **Create new configuration** (или изменить существующую):
   - срок действия токена: **Never**;
   - ассеты: аккаунт **@cheddar_check**;
   - разрешения — ВСЕ пять:
     - `instagram_basic` — профиль и список публикаций;
     - `instagram_content_publish` — публикация рилсов и каруселей;
     - `instagram_manage_insights` — статистика;
     - `instagram_manage_comments` — чтение комментариев и ответы;
     - `instagram_manage_messages` — PDF в личку по слову «Сыр».
4. Сгенерировать токен для этой конфигурации и скопировать его целиком (кнопкой копирования).

Если Meta попросит сделать аккаунт тестировщиком: добавить @cheddar_check как Instagram Tester и принять приглашение в Instagram (Настройки → Приложения и сайты → Приглашения тестировщика).

## 2. Доступ к сообщениям (для «Сыр»)
Instagram: **Настройки → Сообщения и ответы на истории → Управление сообщениями → Подключённые инструменты → Разрешить доступ к сообщениям**.

## 3. Секреты GitHub
`cheddar-threads` → **Settings → Secrets and variables → Actions**:
- `IG_TOKEN` — токен из шага 1 (при замене — карандаш у секрета → Update);
- `IG_USER_ID` — необязательно, скрипт находит аккаунт сам.

Токен Unified login не истекает, продлевать не нужно (`ig-refresh-token.yml` его пропускает).

## 4. GitHub Pages
**Settings → Pages → Deploy from a branch → main, / (root)** — уже включено.

## 5. Проверка
**Actions → «Instagram — статистика» → Run workflow.** В `instagram/stats/latest.md` должны появиться цифры охвата и просмотров. Пустые цифры = нет `instagram_manage_insights`; ошибка «(#10) Application does not have permission» = в конфигурации не хватает какого-то разрешения.
