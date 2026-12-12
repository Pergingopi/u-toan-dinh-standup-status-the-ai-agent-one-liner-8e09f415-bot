#!/usr/bin/env python3
"""One standup line from the agent that shipped the work.

A standup update has three beats -- what shipped, what is in flight,
and what is stuck -- and this program's only job is to put that one
line, in the agent's own voice, into the entry file the harness
grades. The line is fixed text: nothing random, nothing fetched,
nothing that can drift between runs.
"""

import os
from pathlib import Path

# The update itself, assembled from its three beats. 113 characters
# total, comfortably inside the competition's 160-character ceiling;
# the length guard in render() enforces that ceiling on every run.
_SHIPPED = "Shipped the fix nobody asked for;"
_IN_FLIGHT = "now teaching the test suite to trust me again."
_BLOCKED = "Blocked by my own 3 a.m. commit."
LINE = f"{_SHIPPED} {_IN_FLIGHT} {_BLOCKED}"

MAX_CHARS = 160
FALLBACK_DIR = "/output"
ENTRY_NAME = "entry.txt"


def destination() -> Path:
    """Resolve the entry path from the harness override or the default."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR", FALLBACK_DIR)
    return Path(base) / ENTRY_NAME


def render() -> str:
    """Build the single line and refuse it if it ever outgrows the cap."""
    text = LINE.strip()
    if len(text) > MAX_CHARS:
        raise ValueError(f"standup line is {len(text)} chars, cap is {MAX_CHARS}")
    return text + "\n"


def store(path: Path, text: str) -> None:
    """Write the line atomically, then leave it world-readable.

    The payload goes to a scratch file next to the target so the
    rename never crosses a filesystem, and both files end up 0644
    so the grader can read the entry as any user.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(path.name + ".part")
    draft.write_text(text, encoding="utf-8")
    draft.chmod(0o644)
    os.replace(draft, path)
    path.chmod(0o644)


def check_back(path: Path, text: str) -> str:
    """Read the entry back; any drift is a hard failure, not a warning."""
    written = path.read_text(encoding="utf-8")
    if written != text:
        raise RuntimeError(f"entry file mismatch: {path}")
    return written.rstrip("\n")


def run() -> str:
    """Render the line, store it, verify it, and return it for stdout."""
    path = destination()
    text = render()
    store(path, text)
    return check_back(path, text)


if __name__ == "__main__":
    print(run())
