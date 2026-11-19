# Vibe Coding Portfolio

A GitHub Pages site listing our current vibe coding projects with start date, status, recent activity and test coverage.

- `index.html` renders the list from `projects.json`. No build step.
- `scripts/update.py` refreshes the git-derived fields (start date, last commit, commit counts, 12-week activity, status) from local checkouts under `~/projects`.

## Updating

```sh
python3 scripts/update.py          # or --root /path/to/checkouts
```

Coverage is hand-maintained in each project's `coverage` block: re-run that project's suite with coverage and update `pct`, `tests` and `measured`. Use `note` for caveats, `upstream` (`author`, `url`) to credit the original of a fork, and `started_override` when git history predates the project's current incarnation.

To add a project, append an entry with `name`, `path`, `repo` (or `null`), `visibility`, `description`, `stack` and `coverage`, then run the update script.

## Preview locally

`fetch` doesn't work over `file://`, so serve the folder:

```sh
python3 -m http.server 8000
```

## Monthly auto-refresh

`scripts/refresh.sh` runs `update.py` and commits and pushes `projects.json` if it changed. A launchd agent on Pete's Mac (`~/Library/LaunchAgents/com.peteboucher.portfolio-refresh.plist`) runs it at 09:00 on the 1st of each month (or on next wake). Logs go to `~/Library/Logs/portfolio-refresh.log`. Coverage is not refreshed automatically.
