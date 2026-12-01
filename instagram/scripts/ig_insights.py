"""Статистика Instagram: публикации за 30 дней + подписчики.

Пишет:
- instagram/stats/media.csv — последние значения по каждой публикации (перезаписывается);
- instagram/stats/followers.csv — подписчики по дням (дописывается);
- instagram/stats/latest.md — сводка для задач Claude.
Включает и публикации, сделанные вручную.
"""
import csv
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ig_api import IG, ApiError, call, me, require_token, write_status  # noqa: E402

STATS = IG / "stats"
MSK = timezone(timedelta(hours=3))
BASE = ["reach", "views", "likes", "comments", "shares", "saved", "total_interactions"]
REEL_EXTRA = ["ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
COLS = ["date", "type", "media_id", "permalink", "caption"] + BASE + ["avg_watch_s", "total_watch_s"]


def insights(mid: str, metrics: list[str]) -> dict:
    """Запрашивает метрики; если какая-то не поддерживается — выкидывает её и повторяет."""
    metrics = list(metrics)
    while metrics:
        try:
            d = call("GET", f"/{mid}/insights", {"metric": ",".join(metrics)})
            out = {}
            for m in d.get("data", []):
                v = m.get("values", [{}])[0].get("value", m.get("total_value", {}).get("value"))
                out[m["name"]] = v
            return out
        except ApiError as e:
            bad = [m for m in metrics if m in str(e)]
            if not bad:
                print(f"  {mid}: {e}")
                return {}
            metrics = [m for m in metrics if m not in bad]
    return {}


def main() -> int:
    if not require_token():
        return 0
    acc = me()
    uid = acc["user_id"]
    try:
        perms = call("GET", "/me/permissions").get("data", [])
        print("Разрешения токена:", ", ".join(f"{p.get('permission')}={p.get('status')}" for p in perms) or "—")
    except ApiError as e:
        print("Разрешения токена узнать не удалось:", str(e)[:300])
    STATS.mkdir(parents=True, exist_ok=True)
    today = datetime.now(MSK).date().isoformat()

    # подписчики
    fpath = STATS / "followers.csv"
    rows = list(csv.reader(fpath.open(encoding="utf-8"))) if fpath.exists() else [["date", "followers", "media"]]
    rows = [r for r in rows if r and r[0] != today]
    rows.append([today, str(acc.get("followers_count", "")), str(acc.get("media_count", ""))])
    with fpath.open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(rows)

    # публикации за 30 дней
    since = datetime.now(timezone.utc) - timedelta(days=30)
    media, url = [], f"/{uid}/media"
    params = {"fields": "id,caption,media_type,media_product_type,permalink,timestamp", "limit": "50"}
    while url:
        d = call("GET", url, params)
        for m in d.get("data", []):
            ts = datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00"))
            if ts >= since:
                media.append((ts, m))
        nxt = d.get("paging", {}).get("next")
        url, params = (nxt, {}) if nxt and media and media[-1][0] >= since else (None, None)

    out = []
    for ts, m in sorted(media, key=lambda x: x[0]):
        is_reel = m.get("media_product_type") == "REELS"
        v = insights(m["id"], BASE + (REEL_EXTRA if is_reel else []))
        avg = v.get("ig_reels_avg_watch_time")
        tot = v.get("ig_reels_video_view_total_time")
        out.append({
            "date": ts.astimezone(MSK).strftime("%Y-%m-%d %H:%M"),
            "type": "reel" if is_reel else m.get("media_type", "").lower(),
            "media_id": m["id"], "permalink": m.get("permalink", ""),
            "caption": (m.get("caption") or "").split("\n")[0][:60],
            **{k: v.get(k, "") for k in BASE},
            "avg_watch_s": round(avg / 1000, 1) if isinstance(avg, (int, float)) else "",
            "total_watch_s": round(tot / 1000) if isinstance(tot, (int, float)) else "",
        })
    with (STATS / "media.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)

    lines = [f"# Статистика Instagram @{acc.get('username')} — {datetime.now(MSK):%d.%m.%Y %H:%M} МСК", "",
             f"Подписчики: {acc.get('followers_count')} · публикаций всего: {acc.get('media_count')}", "",
             "Публикации за 30 дней (новые внизу). Досмотр — среднее время просмотра рилса, с.", "",
             "| дата | тип | охват | просм. | досмотр, с | лайки | комм. | репосты | сохр. | подпись |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['date']} | {r['type']} | {r['reach']} | {r['views']} | {r['avg_watch_s']} | "
                     f"{r['likes']} | {r['comments']} | {r['shares']} | {r['saved']} | {r['caption'].replace('|', '/')} |")
    lines += ["", "Скип-рейт и «досмотр %» API не отдаёт — их Никита присылает из приложения, когда может."]
    (STATS / "latest.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # медиа старше 14 дней больше не нужны Instagram (в истории git они остаются)
    queued = " ".join(p.read_text(encoding="utf-8") for p in (IG / "queue").glob("*.json"))
    cutoff = (datetime.now(MSK) - timedelta(days=14)).date().isoformat()
    for f in (IG / "media").glob("20??-??-??*"):
        if f.name[:10] < cutoff and f.name not in queued:
            f.unlink()

    write_status(f"ok: статистика обновлена {datetime.now(MSK):%d.%m %H:%M} МСК")
    print(f"Записано публикаций: {len(out)}, подписчиков: {acc.get('followers_count')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
