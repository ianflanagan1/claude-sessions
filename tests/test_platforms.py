"""Telling which of the systems claude-sessions runs on sys.platform names."""

from claude_sessions import platforms
from claude_sessions.platforms import Platform


def test_darwin_is_macos() -> None:
    assert platforms.named("darwin") is Platform.MAC


def test_linux_is_linux() -> None:
    assert platforms.named("linux") is Platform.LINUX


def test_a_system_it_doesnt_run_on_is_none() -> None:
    assert platforms.named("win32") is None
