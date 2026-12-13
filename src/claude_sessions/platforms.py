"""The operating systems claude-sessions runs on, which keep the editors' state in different
places."""

from enum import Enum


class Platform(Enum):
    """Each system claude-sessions runs on, valued as sys.platform names it. It runs only where
    it's been tried: elsewhere asking whether a process runs can end it, as Windows's os.kill ends
    a process whatever the signal."""

    MAC = "darwin"
    LINUX = "linux"


def named(name: str) -> Platform | None:
    """The platform sys.platform calls name, or None when claude-sessions doesn't run there."""
    return next((platform for platform in Platform if platform.value == name), None)
