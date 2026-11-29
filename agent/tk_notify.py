#!/usr/bin/env python3.11
"""Claude Code Notification hook: tells the dispatcher that a session waits for the operator.

Reports permission prompts and clears them when work resumes.
"""
import fcntl
import json
import os
from pathlib import Path
import sys
from uuid import UUID, uuid4

from remote import api
from tk_claude import load_environment

RESUME_HOOKS = {"UserPromptSubmit", "PostToolUse"}


def attention_dir():
    return Path.home() / ".claude-remote" / "attention"


def report(payload):
    waiting = payload.get("notification_type") == "permission_prompt"
    if not waiting and payload.get("hook_event_name") not in RESUME_HOOKS:
        return False
    session = str(UUID(payload["session_id"]))
    directory = attention_dir()
    marker = directory / session
    if not waiting and not marker.is_file():
        return False
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Async hooks can overlap. Keep the marker and its dispatcher event in order.
    with (directory / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = f"/sessions/{session}/events"
        if not waiting:
            if not marker.is_file():
                return False
            load_environment()
            api(path, {"id": marker.read_text(), "kind": "resumed"})
            marker.unlink()
            return True
        load_environment()
        project = Path(payload.get("cwd") or ".").name or "Claude"
        try:
            api("/sessions/upsert", {"id": session, "project": project[:160], "mode": "interactive"})
        except Exception:
            pass
        detail = f"{project}: {payload.get('message') or 'Claude wartet auf dich'}"[:500]
        marker.write_text(str(uuid4()))
        api(path, {"id": str(uuid4()), "kind": "attention", "detail": detail})
        return True


def main():
    try:
        report(json.load(sys.stdin))
    except Exception as error:
        log = Path(os.environ.get("TK_NOTIFY_LOG", Path.home() / ".claude-remote" / "tk-notify.log"))
        try:
            log.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with log.open("a") as file:
                file.write(f"{type(error).__name__}: {error}\n")
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
