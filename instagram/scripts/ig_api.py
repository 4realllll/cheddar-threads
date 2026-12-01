"""Общий код для Instagram API with Instagram Login (graph.instagram.com).

Только стандартная библиотека. Токен — переменная окружения IG_TOKEN.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://graph.instagram.com/" + os.environ.get("IG_API_VERSION", "v26.0")
IG = Path(__file__).resolve().parent.parent          # папка instagram/
REPO = os.environ.get("GITHUB_REPOSITORY", "4realllll/cheddar-threads")
OWNER, NAME = REPO.split("/")
# Медиа отдаются через GitHub Pages этого (публичного) репозитория
PAGES = f"https://{OWNER.lower()}.github.io/{NAME}/instagram/media/"
STATUS = IG / "stats" / "status.md"


class ApiError(RuntimeError):
    pass


def token() -> str:
    return os.environ.get("IG_TOKEN", "").strip()


def call(method: str, path: str, params: dict | None = None, json_body: dict | None = None) -> dict:
    params = dict(params or {})
    params["access_token"] = token()
    url = path if path.startswith("http") else f"{API}{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{urllib.parse.urlencode(params)}")
    elif json_body is not None:
        req = urllib.request.Request(
            f"{url}?{urllib.parse.urlencode(params)}",
            data=json.dumps(json_body).encode(), method="POST",
            headers={"Content-Type": "application/json"})
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise ApiError(f"{method} {path} -> HTTP {e.code}: {body}") from None


def me() -> dict:
    """{'user_id': ..., 'username': ...}. user_id — id профессионального аккаунта."""
    try:
        d = call("GET", "/me", {"fields": "user_id,username,followers_count,media_count"})
    except ApiError as e:
        if '"code":190' in str(e) or "OAuth" in str(e):
            write_status("not_configured: Meta не принимает IG_TOKEN (неверный или истёкший токен) — "
                         "сгенерировать новый по instagram/docs/setup-meta.md и обновить секрет")
        raise
    d["user_id"] = os.environ.get("IG_USER_ID", "").strip() or d.get("user_id") or d.get("id")
    return d


def write_status(text: str) -> None:
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(text.strip() + "\n", encoding="utf-8")


def require_token() -> bool:
    """Без токена не падаем (чтобы не слать письма до настройки), а пишем статус."""
    if token():
        return True
    print("Нет секрета IG_TOKEN — Instagram ещё не настроен (instagram/docs/setup-meta.md).")
    write_status("not_configured: нет секрета IG_TOKEN, см. instagram/docs/setup-meta.md")
    return False
