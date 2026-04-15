import os
from pathlib import Path

import requests

SYSTEM = (
    "Write a single Conventional Commits message for this staged diff. "
    "Format: type(scope): summary. Lowercase summary, no trailing period, "
    "under 72 chars. Reply with only the message."
)


def _guess_scope(files):
    """Use the most common top-level directory as the scope."""
    parts = [Path(f).parts[0] for f in files if "/" in f or "\\" in f]
    if not parts:
        return ""
    common = max(set(parts), key=parts.count)
    return common


def _guess_type(files):
    if not files:
        return "chore"
    if all("test" in f.lower() for f in files):
        return "test"
    if all(f.lower().endswith((".md", ".rst", ".txt")) for f in files):
        return "docs"
    if any(f.lower().endswith((".yml", ".yaml", ".toml", ".cfg", ".ini")) for f in files):
        return "chore"
    return "feat"


def heuristic(files):
    ctype = _guess_type(files)
    scope = _guess_scope(files)
    if len(files) == 1:
        name = Path(files[0]).name
        summary = f"update {name}"
    else:
        summary = f"update {len(files)} files"
    head = f"{ctype}({scope})" if scope else ctype
    return f"{head}: {summary}"


def generate(diff, files):
    key = os.environ.get("OPENAI_API_KEY")
    if not key or not diff.strip():
        return heuristic(files)

    base = os.environ.get("AICOMMIT_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("AICOMMIT_MODEL", "gpt-4o-mini")
    try:
        resp = requests.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": diff[:6000]},
                ],
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip().splitlines()[0]
    except Exception:
        return heuristic(files)
