# Security Policy

## Supported Versions

GitHub Balance Tracker is a static log and dashboard published from the `main`
branch. Only the latest commit on `main` receives security fixes.

| Version | Supported |
| --- | --- |
| `main` (latest) | ✅ |
| Older commits and forks | ❌ |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

If you find a security issue in this repository — for example in `scripts/`,
the GitHub Actions workflow, or the generated dashboard under `docs/` — report
it privately:

1. Open the repository's **Security** tab and select **Report a vulnerability**
   (GitHub private vulnerability reporting), or
2. Email **kevxcode@gmail.com** with a description, steps to reproduce, and the
   potential impact.

You can expect an acknowledgement as soon as possible and updates while the
report is reviewed. Please give us a reasonable opportunity to fix the issue
before disclosing it publicly.

## Scope

**In scope:**

- Automation scripts (`scripts/add_day.py`, `scripts/capture_cards.mjs`,
  `scripts/dashboard.py`, `scripts/overview.py`, `scripts/run_daily.ps1`)
- GitHub Actions workflows (`.github/workflows/`)
- The generated dashboard and its template (`docs/`,
  `scripts/dashboard_template.html`, `assets/overview.svg`)

**Out of scope:**

- The accuracy of GitWorth estimates or the content and security of the
  third-party GitWorth site (`my.gitworth.workers.dev`). For data or display
  problems in this repository, open a bug report. For issues with the GitWorth
  site itself, contact its operator.
- Vulnerabilities in GitHub, GitHub Pages, Playwright, browsers, or other
  third-party services; report those to the respective vendor.
