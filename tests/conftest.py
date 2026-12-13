"""What every test needs."""

import pytest

# A git hook runs with variables that point git at the repository being committed, and fix the
# commit's author and date. Inside the pre-commit hook they would reach the git the tests run,
# in their own throwaway repositories and through claude-sessions.
_GIT_HOOK_VARIABLES = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_PREFIX",
    "GIT_EDITOR",
    "GIT_AUTHOR_NAME",
    "GIT_AUTHOR_EMAIL",
    "GIT_AUTHOR_DATE",
    "GIT_COMMITTER_NAME",
    "GIT_COMMITTER_EMAIL",
    "GIT_COMMITTER_DATE",
)


@pytest.fixture(autouse=True)
def no_git_hook_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in _GIT_HOOK_VARIABLES:
        monkeypatch.delenv(name, raising=False)
