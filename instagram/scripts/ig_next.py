"""Сколько секунд ждать до ближайшей публикации в instagram/queue.

Печатает: -1 — очередь пуста или пауза; 0 — что-то уже пора (или не вышло по ссылке — повторить
через минуту-другую); иначе — секунды до ближайшего publish_at.
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

IG = Path(__file__).resolve().parent.parent
MSK = timezone(timedelta(hours=3))

if (IG / "PAUSE").exists():
    print(-1)
    raise SystemExit
now = datetime.now(timezone.utc)
waits = []
for f in (IG / "queue").glob("*.json"):
    try:
        at = datetime.fromisoformat(json.loads(f.read_text(encoding="utf-8"))["publish_at"])
    except (ValueError, KeyError):
        continue
    if at.tzinfo is None:
        at = at.replace(tzinfo=MSK)
    waits.append(max(0, int((at - now).total_seconds())))
print(min(waits) if waits else -1)
