#!/usr/bin/env python3
"""Add the next daily GitWorth entry to the GitHub Balance Tracker.

Downloads the current GitWorth cards for both accounts, stores them in
assets/Tag_<N>/, appends the new day to data/history.json, updates README.md,
regenerates assets/overview.svg and rebuilds the GitHub Pages dashboard in docs/.
"""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent
HISTORY_PATH = ROOT / "data" / "history.json"
README_PATH = ROOT / "README.md"
OVERVIEW_PATH = ROOT / "assets" / "overview.svg"
TZ = ZoneInfo("Europe/Berlin")
ACCOUNTS = ("kevxcode", "kevindepro10-cool")
MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)

sys.path.insert(0, str(SCRIPTS))
from dashboard import write_dashboard  # noqa: E402
from overview import render_overview  # noqa: E402


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


def money(value: int) -> str:
    return f"${value:,}"


def plus_money(value: int) -> str:
    return f"+${value:,}" if value >= 0 else f"-${abs(value):,}"


def combined(day: dict) -> int:
    return sum(int(day["values"][account]["total"]) for account in ACCOUNTS)


def long_date(iso_date: str) -> str:
    d = date.fromisoformat(iso_date)
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def render_alt(history: dict) -> str:
    days = history["days"]
    groups: list[list] = []
    for day in days:
        total = combined(day)
        if groups and groups[-1][0] == total:
            groups[-1][1].append(day["day"])
        else:
            groups.append([total, [day["day"]]])

    def day_label(ids: list[int]) -> str:
        if len(ids) == 1:
            return f"Day {ids[0]}"
        if len(ids) == 2:
            return f"Day {ids[0]} and Day {ids[1]}"
        return ", ".join(f"Day {i}" for i in ids[:-1]) + f", and Day {ids[-1]}"

    parts = [f"{money(total)} on {day_label(ids)}" for total, ids in groups]
    latest = days[-1]
    lv = latest["values"]
    return (
        "GitHub Balance Tracker — balance ledger for @kevxcode and @kevindepro10-cool. "
        f"Combined GitWorth estimate: {', '.join(parts)}. "
        f"Day {latest['day']}: @kevxcode {money(int(lv['kevxcode']['total']))}, "
        f"@kevindepro10-cool {money(int(lv['kevindepro10-cool']['total']))}. "
        "Estimates only."
    )


def render_glance(history: dict) -> str:
    days = history["days"]
    lines = [
        "| Snapshot | @kevxcode | @kevindepro10-cool | Combined |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for day in days:
        label = f"Day {day['day']}"
        if day["day"] == 1:
            label += f" — {long_date(day['date'])}"
        k = int(day["values"]["kevxcode"]["total"])
        c = int(day["values"]["kevindepro10-cool"]["total"])
        lines.append(f"| **{label}** | {money(k)} | {money(c)} | {money(k + c)} |")

    first, last = days[0], days[-1]
    fv, lv = first["values"], last["values"]
    k_delta = int(lv["kevxcode"]["total"]) - int(fv["kevxcode"]["total"])
    c_delta = int(lv["kevindepro10-cool"]["total"]) - int(fv["kevindepro10-cool"]["total"])
    comb_first = combined(first)
    comb_delta = combined(last) - comb_first
    comb_pct = comb_delta / comb_first * 100 if comb_first else 0.0
    lines.append(
        f"| **Change, Day 1 → Day {last['day']}** | **{plus_money(k_delta)}** | "
        f"**{plus_money(c_delta)}** | **{plus_money(comb_delta)} ({comb_pct:+.1f}%)** |"
    )
    return "\n".join(lines)


def render_day_section(day: dict, previous: dict | None = None) -> str:
    n = day["day"]
    v = day["values"]
    k = int(v["kevxcode"]["total"])
    c = int(v["kevindepro10-cool"]["total"])
    kp = v["kevxcode"]["percent"]
    cp = v["kevindepro10-cool"]["percent"]

    title = f"### Day {n}"
    if n == 1:
        title += f" — {long_date(day['date'])}"

    lines = [
        title,
        "",
        "| @kevxcode | @kevindepro10-cool |",
        "|:---:|:---:|",
        f"| ![Day {n} — @kevxcode: {money(k)}, {kp} of torvalds](assets/Tag_{n}/Tag_{n}_kevxcode.png) "
        f"| ![Day {n} — @kevindepro10-cool: {money(c)}, {cp} of torvalds](assets/Tag_{n}/Tag_{n}_kevindepro10-cool.png) |",
        f"| **{money(k)}** | **{money(c)}** |",
        f"| {kp} of torvalds | {cp} of torvalds |",
        "",
    ]
    comb = k + c
    line = f"**Combined value — Day {n}:** {money(k)} + {money(c)} = **{money(comb)}**"
    if previous is not None:
        delta = comb - combined(previous)
        if delta > 0:
            line += f" *(up ${delta:,} from Day {previous['day']})*"
        elif delta < 0:
            line += f" *(down ${abs(delta):,} from Day {previous['day']})*"
        else:
            line += f" *(unchanged from Day {previous['day']})*"
    lines.append(line)
    return "\n".join(lines)


def update_readme(readme: str, history: dict, insert_new_day: bool = False) -> str:
    # Overview image alt text
    alt = render_alt(history)
    alt_pattern = re.compile(r'(<img src="assets/overview\.svg" width="100%" alt=")[^"]*(" />)')
    readme, count = alt_pattern.subn(lambda m: m.group(1) + alt + m.group(2), readme, count=1)
    if count != 1:
        raise RuntimeError("Could not find the overview image tag in README.md")

    # At a glance table
    glance_pattern = re.compile(r"(## At a glance\n\n).*?(\n\n## Daily log)", re.DOTALL)
    readme, count = glance_pattern.subn(
        lambda m: m.group(1) + render_glance(history) + m.group(2), readme, count=1
    )
    if count != 1:
        raise RuntimeError("Could not find the At a glance table in README.md")

    # Repository layout day range
    last_day = history["days"][-1]["day"]
    readme = re.sub(r"Tag_1/ … Tag_\d+/", f"Tag_1/ … Tag_{last_day}/", readme, count=1)

    # New day section before "How it works"
    if insert_new_day:
        days = history["days"]
        new_day = days[-1]
        previous = days[-2] if len(days) > 1 else None
        section = render_day_section(new_day, previous)
        marker = "\n## How it works"
        if marker not in readme:
            raise RuntimeError("Could not find the '## How it works' section in README.md")
        idx = readme.index(marker)
        readme = readme[:idx].rstrip("\n") + "\n\n" + section + "\n" + readme[idx:]

    return readme


def capture_cards(out_dir: str) -> dict:
    cmd = ["node", str(SCRIPTS / "capture_cards.mjs"), out_dir, *ACCOUNTS]
    subprocess.run(cmd, cwd=ROOT, check=True)
    captured_file = Path(out_dir) / "captured.json"
    return json.loads(captured_file.read_text(encoding="utf-8"))


def set_github_outputs(values: dict[str, str]) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    if not target:
        return
    with open(target, "a", encoding="utf-8") as fh:
        for key, value in values.items():
            fh.write(f"{key}={value}\n")


def append_step_summary(text: str) -> None:
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if not target:
        return
    with open(target, "a", encoding="utf-8") as fh:
        fh.write(text + "\n")


def main() -> int:
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    days = history["days"]
    today = datetime.now(TZ).date().isoformat()
    force = env_flag("FORCE")
    dry_run = env_flag("DRY_RUN")

    if not force and days and days[-1]["date"] == today:
        last = days[-1]
        print(f"Today's entry already exists: Day {last['day']} ({today}). Nothing to add.")
        set_github_outputs({"changed": "false", "day": ""})
        return 0

    next_day = max(int(day["day"]) for day in days) + 1 if days else 1

    with tempfile.TemporaryDirectory(prefix="gitworth-") as tmp:
        captured = capture_cards(tmp)

        new_values: dict[str, dict] = {}
        for account in ACCOUNTS:
            if account not in captured:
                raise RuntimeError(f"Missing captured data for {account}")
            info = captured[account]
            png = Path(info["file"])
            if not png.is_file():
                raise RuntimeError(f"Captured card for {account} not found: {png}")
            new_values[account] = {
                "total": int(info["total"]),
                "percent": str(info["percent"]).strip(),
            }
            if info.get("sample") or info.get("referenceSample"):
                print(f"Warning: {account} card used a snapshot/benchmark profile.")

        new_history = copy.deepcopy(history)
        new_entry = {"day": next_day, "date": today, "values": new_values}
        new_history["days"].append(new_entry)

        tag_dir = ROOT / "assets" / f"Tag_{next_day}"
        tag_dir.mkdir(parents=True, exist_ok=True)
        for account in ACCOUNTS:
            source = Path(captured[account]["file"])
            target = tag_dir / f"Tag_{next_day}_{account}.png"
            shutil.copyfile(source, target)

        readme = README_PATH.read_text(encoding="utf-8")
        new_readme = update_readme(readme, new_history, insert_new_day=True)
        new_svg = render_overview(new_history)

        HISTORY_PATH.write_text(
            json.dumps(new_history, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        README_PATH.write_text(new_readme, encoding="utf-8", newline="\n")
        OVERVIEW_PATH.write_text(new_svg, encoding="utf-8", newline="\n")
        write_dashboard(new_history)

    k = new_values["kevxcode"]["total"]
    c = new_values["kevindepro10-cool"]["total"]
    summary = (
        f"Day {next_day} ({today}): @kevxcode ${k:,}, @kevindepro10-cool ${c:,}, "
        f"combined ${k + c:,}"
        + (" (dry run, not committed)" if dry_run else "")
    )
    print(summary)
    append_step_summary(f"**{summary}**")
    set_github_outputs({"changed": "true", "day": str(next_day)})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
