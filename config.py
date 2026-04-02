"""Reads config.txt and exposes provider settings."""

from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.txt"

PROVIDER = "ollama"
GEMINI_API_KEY = None
CLAUDE_API_KEY = None


def _load():
    global PROVIDER, GEMINI_API_KEY, CLAUDE_API_KEY
    if not CONFIG_PATH.exists():
        return
    for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if key == "PROVIDER":
            PROVIDER = value.lower()
        elif key == "GEMINI_API_KEY":
            GEMINI_API_KEY = value
        elif key == "CLAUDE_API_KEY":
            CLAUDE_API_KEY = value


_load()
