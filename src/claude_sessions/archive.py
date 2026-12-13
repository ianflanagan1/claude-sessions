"""The sessions archived in the Claude Code extension for VS Code and its forks. The extension keeps
them in the editor's own state, a SQLite database under the editor's user data directory, as the
hiddenSessionIds list in the extension's row. Archiving, by hand or after the extension's
archiveInactiveSessions days, adds to that list; it doesn't end the session's process."""

import sqlite3
from pathlib import Path
from typing import assert_never

import msgspec

from claude_sessions import decoded
from claude_sessions.platforms import Platform

_EDITORS = ("Code", "Code - Insiders", "Cursor", "VSCodium")
_STATE = Path("User") / "globalStorage" / "state.vscdb"
# The extension's id, which VS Code has stored with a capital A.
_EXTENSION = "anthropic.claude-code"


def parse(state: str) -> frozenset[str]:
    """The ids in the extension's state's hiddenSessionIds, or none when it can't be read as a
    list of them. An entry that isn't text is skipped."""
    record = decoded.table(state)
    ids = decoded.as_list(record.get("hiddenSessionIds")) if record is not None else None
    if ids is None:
        return frozenset()
    return frozenset(i for i in ids if isinstance(i, str))


def databases(platform: Platform | None, home: Path, config_home: str | None) -> list[Path]:
    """Where each editor keeps its state on this platform: under ~/Library/Application Support
    on macOS, and $XDG_CONFIG_HOME, or ~/.config, on Linux. Other platforms, None, have none, so
    nothing there counts as archived."""
    match platform:
        case Platform.MAC:
            root = home / "Library" / "Application Support"
        case Platform.LINUX:
            root = Path(config_home) if config_home else home / ".config"
        case None:
            return []
        case _:
            assert_never(platform)
    return [root / editor / _STATE for editor in _EDITORS]


def archived(databases: list[Path]) -> frozenset[str]:
    """Every session archived in any of these editors' databases. A database that's missing,
    locked or not laid out as expected adds none."""
    ids: frozenset[str] = frozenset()
    for database in databases:
        if database.is_file():
            ids |= parse(_state(database) or "")
    return ids


def _state(database: Path) -> str | None:
    try:
        # Read-only, so the editor, which holds it open, is never disturbed.
        with sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True) as connection:
            cursor = connection.execute(
                "SELECT value FROM ItemTable WHERE lower(key) = ?", (_EXTENSION,)
            )
            # One row of one column, holding text; there's none when the row is missing.
            (value,) = msgspec.convert(cursor.fetchone(), type=tuple[str])
    except (sqlite3.Error, msgspec.ValidationError):
        return None
    return value
