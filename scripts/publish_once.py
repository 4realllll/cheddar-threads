"""One irreversible publish attempt per content key, even across runner crashes."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import unicodedata
import uuid


class Held(RuntimeError):
    pass


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def keys(channel, file, content, archive):
    if (archive / file.name).exists():
        raise Held("Archived filename")
    result = {"slot-" + digest(file.name.encode())}
    if channel == "threads":
        text = normalized(content)
        for old in archive.glob("*.txt"):
            if normalized(old.read_text(encoding="utf-8-sig").split("\n---\nthreads_id:")[0]) == text:
                raise Held("Already in Threads archive")
        result.add("text-" + digest(text.encode()))
    else:
        def paths(item):
            return [item["video"]] if item["type"] == "reel" else item["images"]

        def fingerprint(names):
            hashes = []
            for name in names:
                path = (archive.parent / name).resolve()
                if not path.is_relative_to((archive.parent / "media").resolve()) or not path.is_file():
                    raise Held("Missing or invalid media")
                with path.open("rb") as stream:
                    hashes.append(hashlib.file_digest(stream, "sha256").hexdigest())
            return digest(" ".join(sorted(hashes)).encode())

        names = paths(content)
        signature = fingerprint(names)
        caption = normalized(content.get("caption", ""))
        for old in archive.glob("*.json"):
            previous = json.loads(old.read_text(encoding="utf-8-sig"))
            prior = paths(previous)
            if prior == names or (caption and normalized(previous.get("caption", "")) == caption):
                raise Held("Instagram archive match")
            if all((archive.parent / n).is_file() for n in prior) and fingerprint(prior) == signature:
                raise Held("Previously published media")
        result.add("media-" + signature)
        if caption:
            result.add("caption-" + digest(caption.encode()))
    return ["refs/tags/cheddar-once/" + channel + "/" + key for key in sorted(result)]


def reserve(refs):
    # Unique empty-tree commit. Atomic ref creation must succeed for ALL keys.
    def git(*args, data=b""):
        p = subprocess.run(["git", *args], input=data, capture_output=True, timeout=60)
        if p.returncode:
            raise Held("Reservation denied or uncertain. Reconcile before resending.")
        return p.stdout.decode().strip()

    if os.getenv("GITHUB_REF") != "refs/heads/main":
        raise Held("Only main can publish")
    try:
        tree = git("mktree")
        marker = git("-c", "user.name=cheddar-bot", "-c",
                     "user.email=cheddar-bot@users.noreply.github.com",
                     "commit-tree", tree, "-m", "Publish attempt " + uuid.uuid4().hex)
        git("push", "--atomic", "origin", *(marker + ":" + ref for ref in refs))
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Held("Reservation unavailable") from exc
