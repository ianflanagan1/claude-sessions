"""Reading JSON whose layout isn't promised, as Claude Code's files and the editors' state aren't:
decoded only as far as tables and arrays, typed as object below that, so each field is checked as
it's read and one that isn't as expected is skipped, not an error."""

import msgspec


def table(text: str) -> dict[str, object] | None:
    """The JSON object text holds, or None when it isn't one, or isn't JSON."""
    try:
        return msgspec.json.decode(text, type=dict[str, object])
    except msgspec.DecodeError:
        return None


def as_table(value: object) -> dict[str, object] | None:
    """value if it's a table, keyed by strings, or None."""
    try:
        return msgspec.convert(value, type=dict[str, object])
    except msgspec.ValidationError:
        return None


def as_list(value: object) -> list[object] | None:
    """value if it's an array, or None."""
    try:
        return msgspec.convert(value, type=list[object])
    except msgspec.ValidationError:
        return None
