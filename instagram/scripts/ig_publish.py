"""Публикует рилсы и карусели из instagram/queue/*.json, у которых наступил publish_at.

Формат json:
{"type": "reel" | "carousel",
 "publish_at": "2026-12-01T21:00:00+03:00",
 "caption": "...",
 "video": "media/2026-12-01-night.mp4",      # для reel
 "cover": "media/2026-12-01-night.jpg",      # для reel, необязательно
 "images": ["media/2026-12-02-hw-1.jpg", ...],  # для carousel, 2–10 JPEG 1080×1350
 "topic": "...", "hypothesis": "..."}

Пути — относительно папки instagram/. Instagram сам скачивает файлы по публичной
ссылке: сначала пробуем GitHub Pages, если Pages не включены — raw.githubusercontent.com.

Правила:
- файл instagram/PAUSE → ничего не публикуем;
- publish_at в прошлом больше чем на 6 часов → не публикуем (устарело), переносим в skipped/;
- ошибка → attempts += 1; после 3 попыток → failed/. Код выхода 1 (GitHub пришлёт письмо).
"""
import json
import re
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ig_api import IG, PAGES, REPO, ApiError, call, me, require_token, write_status, login_kind  # noqa: E402

sys.path.insert(0, str(IG.parent / "scripts"))
from publish_once import Held, keys, reserve

QUEUE, PUBLISHED = IG / "queue", IG / "published"
SKIPPED, FAILED = IG / "skipped", IG / "failed"
MSK = timezone(timedelta(hours=3))
MAX_ATTEMPTS = 3
STALE = timedelta(hours=6)


def reachable(url: str) -> bool:
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200
    except (urllib.error.URLError, TimeoutError):
        return False


def public_url(rel: str) -> str:
    if not (IG / rel).exists():
        raise ApiError(f"файла {rel} нет в репозитории")
    pages = PAGES + rel.removeprefix("media/") if rel.startswith("media/") else None
    if pages and reachable(pages):
        return pages
    raw = f"https://raw.githubusercontent.com/{REPO}/main/instagram/{rel}"
    if reachable(raw):
        return raw
    raise ApiError(f"{rel} недоступен по публичной ссылке (push ещё не дошёл?)")


def wait_container(cid: str, minutes: int = 10) -> None:
    deadline = time.time() + minutes * 60
    while time.time() < deadline:
        st = call("GET", f"/{cid}", {"fields": "status_code,status"})
        code = st.get("status_code")
        if code in ("FINISHED", "PUBLISHED"):
            return
        if code in ("ERROR", "EXPIRED"):
            raise ApiError(f"контейнер {cid}: {code} {st.get('status')}")
        time.sleep(10)
    raise ApiError(f"контейнер {cid} не обработался за {minutes} мин")


def choose_instagram_music(uid: str, item: dict) -> dict | None:
    """Use authorized audio metadata only; Meta attaches the track server-side."""
    if login_kind() != "unified" or item.get("music_disabled") is True:
        return None
    used = set()
    for path in PUBLISHED.glob("*.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            used.add(str(record.get("instagram_audio_id", "")))
        except (OSError, ValueError):
            continue
    for query in ("instrumental", "lofi", "royalty free instrumental", "sound collection", ""):
        try:
            search = {"audio_type": "music", "user_id": uid}
            if query:
                search["search_query"] = query
            rows = call("GET", "/ig_audio", search).get("audio", []) or []
        except (ApiError, urllib.error.URLError, TimeoutError):
            print("Instagram audio catalog unavailable; original sound retained")
            return None
        for row in rows:
            # This account-scoped catalog contains audio authorized for third-party API use.
            # Organic non-ad Reels do not use the advertisements eligibility flag.
            aid = str(row.get("audio_id", ""))
            if not aid.isdigit() or aid in used:
                continue
            if row.get("audio_type") != "music" or not isinstance(row.get("duration_in_ms"), (int, float)) or row["duration_in_ms"] < 10000:
                continue
            title = str(row.get("title", ""))
            if re.search(r"(?i)explicit|uncensored|18\+", title):
                continue
            return {"id": aid, "title": title, "artist": str(row.get("display_artist", ""))}
    print("No suitable unused Instagram library asset; original sound retained")
    return None


def publish_item(uid: str, item: dict, refs) -> str:
    caption = item.get("caption", "").strip()
    if len(caption) > 2200:
        raise ApiError(f"подпись {len(caption)} символов, лимит 2200")
    if item["type"] == "reel":
        params = {"media_type": "REELS", "video_url": public_url(item["video"]),
                  "caption": caption, "share_to_feed": "true"}
        if item.get("cover"):
            params["cover_url"] = public_url(item["cover"])
        for field in ("instagram_audio_id", "instagram_audio_title", "instagram_audio_artist"):
            item.pop(field, None)
        track = choose_instagram_music(uid, item)
        if track:
            try:
                music_params = dict(params, audio_configuration=json.dumps({
                    "audio_id": track["id"], "audio_volume": 25, "video_volume": 100}))
                cid = call("POST", f"/{uid}/media", music_params)["id"]
                wait_container(cid, 15)
            except ApiError:
                # No final publish or reservation has happened yet; safe to fall back.
                print("Music container not accepted; continuing with original sound")
                track = None
            else:
                item.update(instagram_audio_id=track["id"], instagram_audio_title=track["title"],
                            instagram_audio_artist=track["artist"])
        if not track:
            cid = call("POST", f"/{uid}/media", params)["id"]
            wait_container(cid, 15)
    elif item["type"] == "carousel":
        imgs = item.get("images", [])
        if not 2 <= len(imgs) <= 10:
            raise ApiError(f"в карусели {len(imgs)} слайдов, нужно 2–10")
        children = []
        for rel in imgs:
            c = call("POST", f"/{uid}/media", {"image_url": public_url(rel), "is_carousel_item": "true"})["id"]
            children.append(c)
        for c in children:
            wait_container(c, 5)
        cid = call("POST", f"/{uid}/media", {"media_type": "CAROUSEL",
                                             "children": ",".join(children), "caption": caption})["id"]
        wait_container(cid, 5)
    else:
        raise ApiError(f"неизвестный type: {item.get('type')}")
    reserve(refs)
    return call("POST", f"/{uid}/media_publish", {"creation_id": cid})["id"]


def move(f: Path, dest: Path, item: dict) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f.name).write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f.unlink()


def main() -> int:
    if (IG / "PAUSE").exists():
        print("Есть файл instagram/PAUSE — публикации на паузе.")
        return 0
    files = sorted(QUEUE.glob("*.json"))
    now = datetime.now(timezone.utc)
    due = []
    for f in files:
        item = json.loads(f.read_text(encoding="utf-8"))
        at = datetime.fromisoformat(item["publish_at"])
        if at.tzinfo is None:
            at = at.replace(tzinfo=MSK)
        if at <= now:
            due.append((f, item, at))
    if not due:
        print(f"В очереди {len(files)}, время ещё не пришло.")
        return 0
    if not require_token():
        return 0

    acc = me()
    if acc.get("username", "").casefold() != "cheddar_check":
        return 1
    uid = acc["user_id"]
    print(f"Аккаунт: @{acc.get('username')} ({uid})")
    try:
        lim = call("GET", f"/{uid}/content_publishing_limit", {"fields": "quota_usage,config"})
        print("Лимит публикаций:", lim.get("data", lim))
    except ApiError as e:
        print("Не удалось проверить лимит:", e)

    failed = False
    for f, item, at in due:
        if now - at > STALE:
            item["result"] = f"пропущено: устарело (publish_at {item['publish_at']})"
            move(f, SKIPPED, item)
            print(f"{f.name}: {item['result']}")
            continue
        try:
            refs = keys("instagram", f, item, PUBLISHED)
            mid = publish_item(uid, item, refs)
        except Held as e:
            item["result"] = str(e)
            print(f"{f.name}: {e}")
            move(f, IG / "held", item)
            failed = True
            continue
        except (ApiError, KeyError) as e:
            if "недоступен по публичной ссылке" in str(e):
                print(f"{f.name}: {e} — попробую в следующий запуск")
                continue
            item["attempts"] = item.get("attempts", 0) + 1
            item["last_error"] = str(e)[:1000]
            print(f"{f.name}: ошибка (попытка {item['attempts']}): {e}")
            if item["attempts"] >= MAX_ATTEMPTS:
                move(f, FAILED, item)
                failed = True
            else:
                f.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                failed = True
            continue
        try:
            link = call("GET", f"/{mid}", {"fields": "permalink"}).get("permalink", "")
        except ApiError:
            link = ""
        item.update(media_id=mid, permalink=link,
                    published_at=datetime.now(MSK).isoformat(timespec="minutes"))
        item.pop("last_error", None)
        move(f, PUBLISHED, item)
        print(f"{f.name}: опубликовано {link or mid}")
    write_status(f"ok: последняя проверка публикаций {datetime.now(MSK):%d.%m %H:%M} МСК")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
