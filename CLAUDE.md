# claude-sessions

`decoded`, `registry.parse`, `transcript.summarise`, `transcript.summarise_subagent`, `subagents.meta`, `subagents.returned`, `subagents.running`, `activity.touches`, `archive.parse`, `archive.databases`, `platforms.named`, `processes.parse` and everything in `listing`, `closing` and `attribution` are pure: test them with plain values in `tests/test_decoded.py`, `tests/test_registry.py`, `tests/test_transcript.py`, `tests/test_subagents.py`, `tests/test_activity.py`, `tests/test_archive.py`, `tests/test_platforms.py`, `tests/test_processes.py`, `tests/test_listing.py`, `tests/test_closing.py` and `tests/test_attribution.py`. Reading the files and the editors' databases, asking git and ps, and ending processes are the shell, in `__main__.py`, `registry.running`, `transcript.read`, `subagents.read`, `activity.read`, `archive.archived`, `processes.describe`, `processes.started_at` (it reads the machine's time zone), `processes.terminate` and `git.py`, covered by `tests/test_git.py` against throwaway repositories, `tests/test_archive.py` against throwaway SQLite files, `tests/test_subagents.py` against throwaway subagent files, `tests/test_processes.py` against real child processes and `tests/test_entry_point.py` against a fake `~/.claude` and editor state.

Claude Code's file formats, and the editors' state, aren't a published interface: skip whatever doesn't parse, never fail on it.

## Checks

Every linter, analyzer and unit test runs from the git pre-commit hook,
`.githooks/pre-commit`, which `task setup` turns on. It runs `task
pre-commit`, the fast local gate, which adds what the fixers changed to the
commit. That task refuses to run while the working tree has unstaged changes
or untracked files, so commit with `git add -A && git commit -m "…"`, and
stage everything before running it by hand. No Claude
Code hook checks this project: static-checks leaves alone a project with a
`pre-commit` task.

Run each as `devbox run -- task <name>`:

| Task | Runs |
|---|---|
| `fix` | Every fixer, fixes applied: `uv sync`, ruff's safe fixes and `ruff format`. Fails only when a tool errors, never on a finding it can't fix |
| `fix:check` | The same without fixing: `uv lock --check`, `ruff check --diff`, `ruff format --check`; fails if any would change a file |
| `lint` | The project's own rules: the pinned Python, no comment that turns a check off, no tool settings of the project's own, and `coupled` |
| `analyze` | ruff, basedpyright (`typeCheckingMode: "all"`, so every parameter is annotated and nothing is `Any`), once as macOS and once as Linux, vulture at 100% confidence and `uv audit` |
| `test:unit` | pytest, every test not marked `integration` |
| `test:all` (alias `test`) | pytest, every test |
| `pre-commit` | Refuses unless everything is staged, then `fix`, `lint`, `analyze`, `test:unit`, in that order, then `git add -A`; the hook and `task agent:land` run it |
| `check` | `fix:check`, `lint`, `analyze`, `test:all`; for CI, and changes nothing |

## Tools and layout

The tools, tasks and their settings come from python-preset-ianf-strict-2
(`~/projects/python/presets/python-preset-ianf-strict-2`), pinned to a release
tag on GitHub: `devbox.json` includes its `plugin.json` at that tag,
`pyproject.toml` takes it as the `dev` dependency group, which pins every tool
in `uv.lock`, and each task in `Taskfile.yml` runs the preset's task of the
same name from the copy in `.venv`. Change a check, or the Python pin, in the
preset, not here; it reaches claude-sessions once the preset is released and both tags
here are raised, followed by `uv lock` and `task setup`.

Read JSON and TOML with msgspec: the type checker can't follow what `json`
and `tomllib` return, and ruff reports them. `decoded` reads Claude Code's
files and the editors' state, whose layout isn't promised, a table or an array
at a time, so each field is checked as it's read. Read the platform from
`sys.platform` only in `main`, and pass it down as a `Platform`: basedpyright
checks the code once as macOS and once as Linux, and reads the other's side of
a `sys.platform` comparison as unreachable.

Parallel agent sessions each work in a slot of the agent worktree pool
(`task agent:start`; see `~/projects/agent-worktrees/README.md`), configured by
`.agent-worktrees.toml`. A slot is at `~/agent-worktrees/cli/claude-sessions/slot-NN`, so a
path to anything outside the repository must not be relative. Each slot builds
its own `.venv` from `uv.lock`.

@~/projects/agent-worktrees/AGENT.md
