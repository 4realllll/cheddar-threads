"""Продлевает долгий токен Instagram ещё на 60 дней.

Если Meta вернула новую строку токена и задан секрет GH_PAT (тот же, что для Threads),
обновляет секрет IG_TOKEN. Иначе — ошибка, чтобы GitHub прислал письмо.
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

token = os.environ.get("IG_TOKEN", "").strip()
if not token:
    print("Нет секрета IG_TOKEN — Instagram ещё не настроен, продлевать нечего.")
    sys.exit(0)

if not token.startswith("IG"):
    print("Токен Unified login (системный) не истекает — продлевать не нужно.")
    sys.exit(0)

url = "https://graph.instagram.com/refresh_access_token?" + urllib.parse.urlencode(
    {"grant_type": "ig_refresh_token", "access_token": token})
try:
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read())
except urllib.error.HTTPError as e:
    print(f"Продление не удалось: HTTP {e.code}: {e.read().decode(errors='replace')}")
    sys.exit(1)

new = data.get("access_token", "")
print(f"Токен продлён, действует ещё ~{int(data.get('expires_in', 0)) // 86400} дн.")
if new and new != token:
    pat = os.environ.get("GH_PAT", "").strip()
    if not pat:
        print("Meta выдала новую строку токена, но секрета GH_PAT нет — обновите IG_TOKEN вручную.")
        sys.exit(1)
    subprocess.run(["gh", "secret", "set", "IG_TOKEN", "--body", new,
                    "--repo", os.environ["GITHUB_REPOSITORY"]],
                   check=True, env={**os.environ, "GH_TOKEN": pat})
    print("Секрет IG_TOKEN обновлён.")
