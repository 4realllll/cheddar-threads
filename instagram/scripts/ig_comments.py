"""Комментарии Instagram.

1) Отправляет ответы из instagram/replies/outbox/*.json (их пишет задача Claude «ответы»)
   → переносит файл в replies/sent/ с результатом.
2) Кодовое слово «Сыр»: отвечает под комментарием и присылает PDF в личку
   (private reply), каждому пользователю один раз — stats/syr_sent.csv.
3) Остальные комментарии без ответа аккаунта → replies/inbox.md для задачи Claude.
"""
import csv
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ig_api import IG, PAGES, REPO, ApiError, call, me, require_token  # noqa: E402

MSK = timezone(timedelta(hours=3))
REPL = IG / "replies"
OUTBOX, SENT = REPL / "outbox", REPL / "sent"
INBOX = REPL / "inbox.md"
LEFT = REPL / "left-for-nikita.txt"
SYR = IG / "stats" / "syr_sent.csv"
PDF = "cheddar_shablony_roditelyam.pdf"
SYR_RE = re.compile(r"(^|[^а-яё])сыр([^а-яё]|$)", re.I)
PUBLIC_REPLY = "Отправил! Проверьте сообщения 📩"
DM_TEXT = ("Привет! Это Чеддер 🐭 Как обещал — шаблоны сообщений родителям: "
           "про оплату, пропуски, домашку и не только. Пользуйтесь на здоровье!\n{url}")


def pdf_url() -> str:
    for url in (PAGES + PDF, f"https://raw.githubusercontent.com/{REPO}/main/instagram/media/{PDF}"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                if r.status == 200:
                    return url
        except (urllib.error.URLError, TimeoutError):
            pass
    return PAGES + PDF


def send_outbox() -> bool:
    ok = True
    SENT.mkdir(parents=True, exist_ok=True)
    for f in sorted(OUTBOX.glob("*.json")):
        items = json.loads(f.read_text(encoding="utf-8"))
        for it in items:
            try:
                rid = call("POST", f"/{it['reply_to_id']}/replies", {"message": it["text"]})["id"]
                it["result"] = f"ok {rid}"
            except (ApiError, KeyError) as e:
                it["result"] = f"error: {str(e)[:500]}"
                ok = False
            print(f"ответ на {it.get('reply_to_id')}: {it['result']}")
        (SENT / f.name).write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        f.unlink()
    return ok


def load_syr() -> list[list[str]]:
    if SYR.exists():
        return list(csv.reader(SYR.open(encoding="utf-8")))
    return [["date", "username", "comment_id", "media_id", "result"]]


def main() -> int:
    if not require_token():
        return 0
    acc = me()
    uid, myname = acc["user_id"], acc.get("username", "")
    ok = send_outbox()

    syr_rows = load_syr()
    syr_users = {r[1] for r in syr_rows[1:] if r[4].startswith("ok")}
    syr_comments = {r[2] for r in syr_rows[1:]}
    left = set(LEFT.read_text(encoding="utf-8").split()) if LEFT.exists() else set()

    since = datetime.now(timezone.utc) - timedelta(days=30)
    media = call("GET", f"/{uid}/media", {"fields": "id,caption,timestamp,permalink", "limit": "30"}).get("data", [])
    inbox, link = [], None
    for m in media:
        ts = datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00"))
        if ts < since:
            continue
        cs = call("GET", f"/{m['id']}/comments", {
            "fields": "id,text,username,timestamp,replies{id,text,username,timestamp}", "limit": "50"}).get("data", [])
        for c in cs:
            user = c.get("username", "")
            if user == myname:
                continue
            replies = c.get("replies", {}).get("data", [])
            answered = any(r.get("username") == myname for r in replies)
            text = c.get("text", "")
            if SYR_RE.search(text):
                if c["id"] in syr_comments:
                    continue
                if user in syr_users:
                    syr_rows.append([datetime.now(MSK).isoformat(timespec="minutes"), user, c["id"], m["id"], "skip: уже получал"])
                    continue
                link = link or pdf_url()
                try:
                    call("POST", f"/{uid}/messages", json_body={
                        "recipient": {"comment_id": c["id"]},
                        "message": {"text": DM_TEXT.format(url=link)}})
                    if not answered:
                        call("POST", f"/{c['id']}/replies", {"message": PUBLIC_REPLY})
                    res = "ok"
                    syr_users.add(user)
                except ApiError as e:
                    res = f"error: {str(e)[:300]}"
                    ok = False
                syr_rows.append([datetime.now(MSK).isoformat(timespec="minutes"), user, c["id"], m["id"], res])
                print(f"«Сыр» от @{user}: {res}")
                continue
            if answered or c["id"] in left:
                continue
            cap = (m.get("caption") or "").split("\n")[0][:80]
            thread = "; ".join(f"@{r.get('username')}: {r.get('text', '')}" for r in replies)
            inbox.append(f"- reply_to_id: {c['id']} · @{user} · {c['timestamp'][:16].replace('T', ' ')} UTC\n"
                         f"  пост: «{cap}» ({m.get('permalink', '')})\n"
                         f"  комментарий: {text}" + (f"\n  ветка: {thread}" if thread else ""))

    SYR.parent.mkdir(parents=True, exist_ok=True)
    with SYR.open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(syr_rows)
    head = "# Комментарии Instagram без ответа аккаунта\n\n"
    INBOX.write_text(head + ("\n".join(inbox) if inbox else "Новых комментариев нет") + "\n", encoding="utf-8")
    print(f"В inbox: {len(inbox)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
