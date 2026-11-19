#!/usr/bin/env python3
"""Refresh git-derived fields in projects.json from local checkouts.

Usage: python3 scripts/update.py [--root ~/projects]

Each project in projects.json names a local `path` (relative to --root).
Start date, last commit, commit counts, weekly activity and status are
recomputed from git. Hand-maintained fields (description, coverage, repo,
visibility) are left alone.
"""

import argparse
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "projects.json"
WEEKS = 12


def git(path, *args):
    out = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    return out.stdout.strip()


def status(last, total, today):
    days = (today - last).days
    if days <= 30:
        return "active"
    if total <= 2:
        return "prototype"
    if days <= 180:
        return "paused"
    return "dormant"


def refresh(project, root, today):
    path = root / project["path"]
    dates = git(path, "log", "--format=%ad", "--date=short").splitlines()
    if not dates:
        print(f"skip {project['name']}: no git history at {path}")
        return
    commit_days = [date.fromisoformat(d) for d in dates]
    last, first = commit_days[0], commit_days[-1]
    week_start = today - timedelta(days=today.weekday())
    weekly = [0] * WEEKS
    for d in commit_days:
        idx = (week_start - (d - timedelta(days=d.weekday()))).days // 7
        if 0 <= idx < WEEKS:
            weekly[WEEKS - 1 - idx] += 1
    project.update(
        started=project.get("started_override") or first.isoformat(),
        last_commit=last.isoformat(),
        commits_total=len(commit_days),
        commits_30d=sum(1 for d in commit_days if (today - d).days <= 30),
        weekly=weekly,
        status=status(last, len(commit_days), today),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="~/projects")
    args = parser.parse_args()
    root = Path(args.root).expanduser()
    today = date.today()

    data = json.loads(DATA.read_text())
    for project in data["projects"]:
        refresh(project, root, today)
    data["updated"] = today.isoformat()
    DATA.write_text(json.dumps(data, indent=2) + "\n")
    print(f"updated {len(data['projects'])} projects")


if __name__ == "__main__":
    main()
