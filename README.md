# Vibe Coding Portfolio

A GitHub Pages site listing our current vibe coding projects with start date, status, recent activity and test coverage.

**Live:** https://peteboucher.github.io/portfolio/

## How it works

- `index.html` renders the list from `projects.json` in the browser. No build step; Pages serves `main` from the repo root and rebuilds about a minute after each push.
- `projects.json` holds one entry per project. Some fields are written by the update script, the rest are maintained by hand (see below).
- `scripts/update.py` recomputes the git-derived fields from local checkouts under `~/projects`.
- `scripts/refresh.sh` runs `update.py`, then commits and pushes `projects.json` if anything changed.
- `scripts/com.peteboucher.portfolio-refresh.plist` is a copy of the launchd job that runs `refresh.sh` weekly.

## What's automatic and what isn't

| Updated automatically each week | Needs a human |
|---|---|
| Start date, last commit, status | Test coverage figures |
| Commits in last 30 days, total commits | Adding or removing projects |
| 12-week activity chart | Descriptions, stack tags, repo links, visibility |

### Status rules

Computed by `update.py` from the last commit date:

- **Active**: commit in the last 30 days
- **Paused**: last commit 1–6 months ago
- **Dormant**: no commits for over 6 months
- **Prototype**: only one or two commits and not active

## Weekly auto-refresh

A launchd agent on Pete's Mac runs `scripts/refresh.sh` at 09:00 every Monday. If the Mac is asleep, it runs on next wake. If it's off at that time, that week's run is skipped, so check the "Activity refreshed" date at the bottom of the live page.

It needs the project checkouts at `~/projects/<path>` and working SSH push access to GitHub.

```sh
# See what it did
cat ~/Library/Logs/portfolio-refresh.log

# Run it now
launchctl kickstart gui/$(id -u)/com.peteboucher.portfolio-refresh

# Check it's loaded
launchctl print gui/$(id -u)/com.peteboucher.portfolio-refresh | head

# Turn it off
launchctl bootout gui/$(id -u)/com.peteboucher.portfolio-refresh

# Reinstall (new Mac, or after turning it off)
cp scripts/com.peteboucher.portfolio-refresh.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.peteboucher.portfolio-refresh.plist
```

The plist hard-codes `/Users/pete/projects/portfolio`, so edit it if the repo moves.

## Updating by hand

Refresh the git stats without committing:

```sh
python3 scripts/update.py          # or --root /path/to/checkouts
```

### Coverage

Nothing re-measures coverage for you. Every so often, re-run each project's suite and update its `coverage` block (`pct`, `tests`, `measured`). Commands that worked on 2026-11-19 (write coverage data outside the repos to avoid stray files):

| Project | Command (from the project folder) |
|---|---|
| jobhunter-agent, trading | `.venv/bin/python -m pytest -q --cov` |
| home-auto | `uv run --no-project --python .venv/bin/python --with coverage,pytest python -m coverage run --source=. --omit='*/.venv/*,tests/*' -m pytest -q && uv run --no-project --with coverage python -m coverage report` |
| agentify-toolkit | same as home-auto but `--python 3.13 --with-editable .` and `--source=src` (the 3.10 venv can't parse `agent.py`) |
| minemap | `npm i --no-save @vitest/coverage-v8@<vitest version>` then `npx vitest run --coverage` |
| minecraft-companion (`minecraft-agent`) | `uv run --with coverage python -m coverage run --source=brain -m pytest -q && uv run --with coverage python -m coverage report` (Python brain only) |
| jobhunter-ai | Broken: tests import `src.…`, which no longer exists |

Known caveats, also shown on the page via `note`:

- **Minemap**: vitest only counts files the tests load, so the 98% overstates real coverage.
- **Agentify Toolkit**: 7 of 13 tests need provider API keys, so coverage is low without them.
- **RoachCam, topo, iPhone maintenance, flexi-gen**: no tests.

### Adding a project

Append an entry to `projects.json`, then run `update.py`:

```json
{
  "name": "Display name",
  "path": "folder-under-~/projects",
  "repo": "https://github.com/... or null",
  "visibility": "public | private | local",
  "description": "One or two sentences.",
  "stack": ["Python"],
  "coverage": { "pct": 80.0, "tests": 120, "measured": "YYYY-MM-DD" }
}
```

Optional fields:

- `coverage.note`: a caveat shown under the coverage figure (set `pct: null` with `note: "No tests"` for untested projects)
- `upstream`: `{ "author": "...", "url": "..." }` credits the original of a fork (used for Agentify Toolkit → Lewis Sheridan)
- `started_override`: a start date to use when git history predates the current project (used for the trading bot, revived in 2026 from a 2021 script)

## Things to remember

- **This site is public.** Private and local-only projects (trading bot, jobhunter-ai, topo, iPhone maintenance, flexi-gen) show their names and descriptions without links. Remove an entry if it shouldn't be listed at all.
- **Deliberately left out:** dify and flightscope-public (other people's repos), GlassUmbrella and agile-monkeys (client work), and pre-2026 projects (exoplanets, threex.planets, pyhOn, the old `trading 2` copy).

## Preview locally

`fetch` doesn't work over `file://`, so serve the folder:

```sh
python3 -m http.server 8000
```
