# claude-sessions

Every Claude Code session running on this machine, in any terminal or editor: where it is, what it's on, and whether it needs you.

```
$ claude-sessions
waiting  14h  opus-5-5   58k  dog-cafe-db                                       ~/projects/dog-cafe             main
busy     now  opus-5-5  105k  list claude sessions                              ~/projects/cli/claude-sessions  main
busy     3m   opus-5-5   66k  Repo-fix integration setting failure              ~/projects/cli/repo-tools       main
done     2m   opus-5-5   41k  Fix the release notes                             ~/projects/cli/repo-tools       main
idle     8m   opus-5-5   35k  Repo-fix git init behavior                        ~/projects/cli/repo-tools       main
idle     29m  opus-5-5   33k  Named parameters across TypeScript, Java, C#, Go  ~/projects
➖ 65 sessions (1 waiting, 4 busy, 1 done, 59 idle).
```

Each line is a session's status, how long since it was last active, its model, how much of its context it has used, its title, the directory it last worked in, and the branch checked out there. A directory longer than 35 characters is cut from the left, but no further than keeps different directories apart. Sessions waiting for you come first, then busy ones, then those [done](#done) in the last 2 minutes, then idle ones, each most recently active first. A session that's idle with nothing said in it yet, as when you've just opened a new chat, isn't listed, but is counted, as in `64 sessions (1 waiting, 4 busy, 57 idle, 2 blank).` It's still a process holding memory, and a count that's suddenly all blank says Claude Code's transcripts have changed. One busy or waiting has been given its first prompt, so it's listed. `--active` lists only those waiting, done or busy, or with subagents running.

`claude-sessions <path>` lists only the sessions working in that directory or below it, so `claude-sessions .` lists those working here. The path can be relative or absolute. A session's directory is the one shown, where it last worked, and both are compared with symbolic links resolved. Each directory is then shown from that path, as in `src` or `.claude/worktrees/a1`, and as `.` for the path itself, while a subagent working outside it keeps its full directory. When every line is in the path itself, the directory column is left out, since the count already names it. It combines with `--active`. Everything is then of the sessions working there: the count, blank ones among them, as in `~/projects/cli/claude-sessions: 2 sessions (1 busy, 1 idle).`, and the archived sessions closed.

A session's subagents that are still running are listed under it, in the order they started, as `busy`, titled `↳` and what they were asked to do, in the directory each last worked in, such as a worktree of its own:

```
idle     now  opus-5-5    66k  Repo-fix integration setting failure  ~/projects/cli/repo-tools  main
busy     now  sonnet-5-5  31k  ↳ Transition fields on move           ~/projects/cli/repo-tools  main
```

They aren't counted as sessions. A subagent runs inside its session's process, with no record of its own, so whether it's running is worked out:

- A background subagent runs until its session is told it stopped, and again once it's active after that, as when sent a message. Its session can be idle meanwhile.
- A foreground subagent runs while its session is busy or waiting on it, until its reply ends its turn or the session moves on without it, as when you interrupt it.
- A subagent a workflow started, titled by its label such as `review:java`, runs until the run's journal records what it returned, or the run ends. Its session can be idle meanwhile.
- Any of them ends with its session's process, so one last active before that process started isn't running.

On a terminal the list stays on screen and is redrawn every 2 seconds, cut to fit the window (only the sessions on screen set the columns' widths), until you press Ctrl-C; it then prints the last count. Before each redraw it closes the archived sessions `--close-archived` would, working in the path given, if any, whatever `--active` limits the list to, without reporting them. Piped or captured, it's printed once, as above, and closes nothing.

The title is the name you gave the session, in bold, or one Claude Code gave it; otherwise the title Claude gave the conversation, which it updates as the conversation moves on.

Built on [cli-kit](../cli-kit).

## Done

A session is `done` for 2 minutes after it finishes a turn, so you can see which have work ready for you to look at, then `idle` again. It's done when Claude Code's record says it went idle, by `statusUpdatedAt`, less than 2 minutes ago, it has been given a prompt, and no subagent of it is still at work. That's so whether it runs in an editor's panel or a terminal. Nothing is remembered between runs: a session that finished while you weren't watching the list is idle once 2 minutes have passed.

## Archived

A session you've archived in VS Code or Cursor's Claude Code panel, and that the panel started, has `-archived` after its status, in grey, as in `busy-archived` or `waiting-archived`: the panel no longer shows it, so this list is where you'd see it's still at work or waiting for you. It's ordered, counted and taken as active by its status alone, so `1 busy-archived` counts as `1 busy`. A session you've resumed in a terminal isn't marked, since nothing hides it. While you watch the list, an archived session is closed once it's idle, as below, so `idle-archived` and `done-archived` show only for one that isn't closed yet, such as one whose process has run for under a minute, or in the list printed once, which closes nothing.

## Closing archived sessions

Archiving a session in VS Code or Cursor's Claude Code panel hides it from the list but leaves its process running, holding a couple of hundred MB. `claude-sessions --close-archived` ends them, with SIGTERM, and lists each one it closed; `claude-sessions --close-archived <path>` only those working in that directory or below it, judged as the list judges them. Watching the list on a terminal does the same every 2 seconds. Each session's history stays in its transcript, to open again from the editor's past sessions.

It closes a session only when all of these hold, and keeps it otherwise:

- it's archived in VS Code, VS Code Insiders, Cursor or VSCodium
- it's idle, not busy or waiting for you
- none of its subagents is still running, as one in the background can be while it's idle: a subagent runs in its session's process, so would end with it
- an editor's panel started it: a session you've resumed in a terminal keeps its archived id, but isn't closed
- its process has run for at least a minute, so one you've just opened, even from the archived list, is left alone; how long ago it was archived doesn't matter
- its process is still the one its record names, started when the record says, not a later process given the same pid

The editors keep what's archived in their own state, `User/globalStorage/state.vscdb` under `~/Library/Application Support/<editor>` on macOS and `$XDG_CONFIG_HOME/<editor>`, or `~/.config/<editor>`, on Linux, as the `hiddenSessionIds` in the extension's row. That's read read-only, and a database that's missing or laid out otherwise counts as archiving nothing. Both commands stop with a ⚠️ on any system but macOS and Linux.

## Who changed what

`claude-sessions --changes [<path>]` lists what's uncommitted in the git repository at path, here by default, and which running sessions edited each file since it was last committed. Use it before committing, or before changing files a session may still be working on.

```
$ claude-sessions --changes
 M src/listing.py  Fix the listing (busy)
?? notes.txt       no running session
Commands run here since the last commit: Fix the listing (busy)
➖ 2 files uncommitted in ~/projects/app, 1 edited by a running session.
```

- **Edited** means the session's transcript, or one of its subagents', has a `Write`, `Edit`, `MultiEdit` or `NotebookEdit` call on the file, made after the last commit that changed the file. Any edit to a file never committed counts.
- **Commands run here** lists the sessions that ran a shell command in the repository since its last commit. A command can change any file without naming it, so these may have changed files listed as edited by no running session.
- A busy or waiting session is mid-turn: still working on what it changed. An idle one has stopped, but may not be done.
- Only running sessions are counted. Paths are compared with symbolic links resolved, and each worktree is its own repository.

`--json` prints the same, alone on stdout, for other tools to read: each file's `path`, `status` (git's two letters) and `edited_by`, then `commands_by` and the `unattributed` paths. Each session has its `session_id`, `pid`, `title`, `status`, and `own`, which marks the session running the command, from `CLAUDE_CODE_SESSION_ID`.

## Where it comes from

Claude Code's own files, read directly:

| What | From |
|---|---|
| Sessions running, their status, name and who named them | `~/.claude/sessions/<pid>.json`, one per session; a file whose process has gone is skipped |
| Title, directory, model, context used, last activity | The session's transcript, `~/.claude/projects/<dir>/<session id>.jsonl` |
| Its subagents, what each was asked to do, and whether in the background | `~/.claude/projects/<dir>/<session id>/subagents/agent-<id>.jsonl` and `agent-<id>.meta.json` |
| Its workflows' subagents, and which have returned | The same files in `subagents/workflows/<run id>/`, beside the run's `journal.jsonl` |
| When a workflow run ended | Its record, `~/.claude/projects/<dir>/<session id>/workflows/<run id>.json`, written as it ends |
| When a background subagent stopped | The task notification it sends its session, in the session's transcript |
| When a session's process started, to leave out subagents of an earlier one | `procStart` in `~/.claude/sessions/<pid>.json` |
| What each session edited, and where it ran commands | The tool calls in its transcript, and its subagents' in `~/.claude/projects/<dir>/<session id>/subagents/` and its workflows' in `subagents/workflows/<run id>/` |
| When each session's status last changed | `statusUpdatedAt` in `~/.claude/sessions/<pid>.json` |
| Which sessions are archived | Each editor's `state.vscdb`; see [Closing archived sessions](#closing-archived-sessions) |
| Branch, uncommitted files, when each was last committed | `git` in the session's directory, or the repository given to `--changes`. The transcript's own `gitBranch` is the branch it started on, so isn't used |

These formats are Claude Code's and may change. A record or field it can't read is shown as unknown rather than failing. `claude agents --json` lists the same sessions, but without who named them or the transcript's details.

## Install

```sh
cd ~/projects/cli/claude-sessions
devbox run -- task setup   # turns on the git pre-commit hook, builds .venv, links claude-sessions into ~/.local/bin, then direnv allow
```

## Development

The tools, tasks and their settings come from python-preset-ianf-strict-2, which `pyproject.toml` takes as a dev dependency and `devbox.json` includes, both pinned to its release tag on GitHub.

Before each commit the hook runs `task pre-commit`: it applies ruff's fixes and formatting, then runs ruff, basedpyright, vulture, `uv audit` and the unit tests, and adds the fixers' changes to the commit. Stage everything first (`git add -A`): the hook refuses a commit that leaves changes unstaged or files untracked. `devbox run -- task check` is CI's version: it changes nothing, fails where a fixer would change a file, and runs the integration tests too. `devbox run -- task --list` lists the rest.

Tests are imported by path, so share test helpers through fixtures in `conftest.py`, not by importing it.

To run parallel Claude Code sessions, each in its own worktree, start each with `task agent:start` from the repository root. That needs the agent-worktrees repository checked out at `~/projects/go/agent-worktrees`; the other tasks work without it. `task setup` links the command only in the main checkout, never in an agent slot.

## License

MIT
