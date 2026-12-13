"""Asking the operating system about a session's process, and ending it."""

import os
import signal
import subprocess
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import final

# How `ps -o lstart=` writes a time, with its spacing made single.
_LSTART = "%a %b %d %H:%M:%S %Y"
# etime gives minutes and seconds, and hours too once it has run an hour.
_FEWEST_PARTS, _MOST_PARTS = 2, 3
# `ps -o etime=,lstart=` gives the two, separated by spaces.
_FIELDS = 2


@final
@dataclass(frozen=True)
class Process:
    age: timedelta
    """How long the process has been running, to the second."""
    started: str
    """When it started, as `ps -o lstart=` gives it."""


def parse(output: str) -> Process | None:
    """The process `ps -o etime=,lstart=` describes, on macOS or Linux, or None when the output
    isn't one. etime is the age as [[dd-]hh:]mm:ss."""
    fields = output.split(maxsplit=1)
    if len(fields) != _FIELDS:
        return None
    elapsed, started = fields
    days, _, clock = elapsed.rpartition("-")
    parts = clock.split(":")
    if not (_FEWEST_PARTS <= len(parts) <= _MOST_PARTS) or not all(
        p.isdigit() for p in [*parts, days or "0"]
    ):
        return None
    seconds = 0
    for part in parts:
        seconds = seconds * 60 + int(part)
    age = timedelta(days=int(days or "0"), seconds=seconds)
    return Process(age=age, started=" ".join(started.split()))


def started_at(started: str | None) -> datetime | None:
    """When a process started, from `ps -o lstart=`, in this machine's time zone, as ps gives
    it. None when it isn't such a time."""
    if started is None:
        return None
    try:
        return datetime.strptime(" ".join(started.split()), _LSTART).astimezone()
    except ValueError:
        return None


def describe(pid: int) -> Process | None:
    """The running process with this pid, or None when there's none or ps can't say. ps runs in
    the C locale, since lstart follows the user's locale otherwise (day before month in en_GB),
    and Claude Code records procStart in the C locale's form."""
    try:
        result = subprocess.run(
            ["ps", "-o", "etime=,lstart=", "-p", str(pid)],
            capture_output=True,
            text=True,
            env=os.environ | {"LC_ALL": "C"},
            check=False,
        )
    except OSError:
        return None
    return parse(result.stdout) if result.returncode == 0 else None


def terminate(pid: int) -> bool:
    """Asks the process to end, with SIGTERM, so it shuts down cleanly. False when it had
    already gone or isn't ours to end."""
    try:
        os.kill(pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return False
    return True
