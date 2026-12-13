"""Reading JSON whose layout isn't promised, a table or an array at a time."""

from claude_sessions import decoded


def test_a_json_object_is_a_table() -> None:
    assert decoded.table('{"pid": 1, "message": {"model": "opus"}}\n') == {
        "pid": 1,
        "message": {"model": "opus"},
    }


def test_json_that_isnt_an_object_is_no_table() -> None:
    assert decoded.table("[1, 2]") is None
    assert decoded.table("not json") is None
    assert decoded.table("") is None


def test_a_value_keyed_by_strings_is_a_table() -> None:
    assert decoded.as_table({"model": "opus"}) == {"model": "opus"}
    assert decoded.as_table("opus") is None
    assert decoded.as_table(None) is None


def test_an_array_is_a_list() -> None:
    assert decoded.as_list(["s1", 2]) == ["s1", 2]
    assert decoded.as_list({"s1": 2}) is None
    assert decoded.as_list("s1") is None
