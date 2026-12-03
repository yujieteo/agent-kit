"""Paths and small helpers that every part of agent-kit uses."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("HOME", str(Path.home())))


def repo_skills() -> list[str]:
    """The names of this repository's skills (the folders under skills/), sorted."""
    return sorted(p.name for p in (REPO / "skills").iterdir() if p.is_dir())


def cache_dir() -> Path:
    """agent-kit's cache folder: $XDG_CACHE_HOME/agent-kit, else ~/.cache/agent-kit."""
    return Path(os.environ.get("XDG_CACHE_HOME") or HOME / ".cache") / "agent-kit"


def claude_dir() -> Path:
    """Optional archived Claude Code config/log directory, read-only."""
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude")


def roots(home: Path | None = None) -> dict[str, Path]:
    """The folder that the install writes to, by short name."""
    h = home or HOME
    return {"agents": h / ".agents"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def say(msg: str) -> None:
    print(msg, flush=True)
