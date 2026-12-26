# Contributing to GitHub Balance Tracker

Thanks for helping improve **GitHub Balance Tracker**! This project is a daily
visual ledger of GitWorth estimates for `@kevxcode` and `@kevindepro10-cool`,
published as a README and an interactive GitHub Pages dashboard.

By participating, you agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
For security issues, please read [SECURITY.md](SECURITY.md) instead of opening a
public issue.

## Ways to contribute

- **Report a bug** — use the "Report a bug" issue form for problems with the
  dashboard, scripts, or daily automation.
- **Suggest an improvement** — use the "Suggest an improvement" issue form.
- **Report an accessibility barrier** — see [ACCESSIBILITY.md](ACCESSIBILITY.md)
  or use the accessibility issue form.
- **Fix scripts, dashboard, or docs** — focused pull requests are welcome.

Please do not open pull requests to change historical GitWorth values unless
you are correcting a documented capture error and can link to the evidence.
Daily entries are recorded by the scheduled automation from the GitWorth
snapshots; the dollar amounts are estimates, not financial claims.

## Repository layout

```text
.github/
  workflows/pages.yml      deploys docs/ + assets/ to GitHub Pages
assets/
  Tag_<n>/                 daily GitWorth card screenshots, one per account
  overview.svg             combined-value chart used at the top of README (generated)
data/
  history.json             source-of-truth values for every recorded day
docs/
  index.html               interactive dashboard (generated from history.json)
  data/history.json        live data copy served with the dashboard (generated)
scripts/
  add_day.py               adds the next day (cards, history, README, chart, dashboard)
  capture_cards.mjs        downloads the GitWorth cards via Playwright
  dashboard.py             renders docs/ from data/history.json and the template
  dashboard_template.html  dashboard markup, styles, and chart script
  overview.py              regenerates assets/overview.svg from data/history.json
  run_daily.ps1            scheduled automation runner (entry, commit, push)
  fonts/                   embedded fonts for the overview chart and dashboard
README.md                  the public ledger
website.txt                link to GitWorth
```

## Local setup

Python 3.10+ is required for the scripts. Node.js 18+ is only needed if you run
the Playwright capture script.

```bash
python -m pip install -r requirements.txt
npm ci
```

`scripts/capture_cards.mjs` uses `playwright-core` and needs a local Chromium,
Chrome, or Edge binary. Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to the browser
executable if it cannot be found automatically. The capture target defaults to
`https://my.gitworth.workers.dev` and can be overridden with `GITWORTH_BASE_URL`.

## Generated files and data

`data/history.json` is the source of truth for the recorded values. These files
are generated or updated from it and should **not** be edited by hand:

- `docs/index.html` and `docs/data/history.json` — regenerate with
  `python scripts/dashboard.py`.
- `assets/overview.svg` — regenerate with `python scripts/overview.py`.
- The overview alt text, "At a glance" table, and daily log sections in
  `README.md` — updated by `scripts/add_day.py` when a new day is recorded.

For dashboard or visual changes, edit `scripts/dashboard_template.html` or the
Python renderers, then run `python scripts/dashboard.py` and include the
regenerated files in your pull request.

`python scripts/add_day.py` records the next day from live GitWorth cards and
requires Playwright plus network access. `scripts/run_daily.ps1` wraps it and
automatically commits and pushes to `main` — do not run that runner from a pull
request branch. Maintainers use it for scheduled updates.

## Checks before opening a pull request

Run the relevant checks from the repository root:

```bash
# Python syntax check for all scripts.
python -m py_compile scripts/add_day.py scripts/dashboard.py scripts/overview.py

# JavaScript syntax check for the capture script.
node --check scripts/capture_cards.mjs

# Rebuild generated files if you changed data, templates, or renderers.
python scripts/dashboard.py
python scripts/overview.py
```

Review `git diff` and confirm generated output changes are intentional. Do not
commit a rebuilt dashboard or chart if your change did not affect it.

## Pull requests

- Keep each pull request focused on one change.
- Describe what changed and why, and link related issues (for example,
  `Closes #123`).
- For dashboard or chart changes, include a screenshot or short description of
  the visual and accessibility impact.
- Be responsive to review comments. Maintainers may edit or rebase contributions
  to keep the ledger consistent.
- For larger changes to the dashboard, scripts, or automation, open an issue
  first to discuss the approach.

## License

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE), the same license as this project.
