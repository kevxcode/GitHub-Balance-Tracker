# Accessibility Statement

GitHub Balance Tracker is a visual ledger and dashboard for everyone. We want
the dashboard, README, and contribution process to be usable by as many people
as possible — including people who use screen readers, keyboard-only navigation,
magnification, or reduced motion.

## Our commitment

- We aim to follow the [Web Content Accessibility Guidelines (WCAG) 2.1][wcag]
  at Level AA as a practical target for the GitHub Pages dashboard.
- Accessibility barriers are treated as bugs. Reports are welcome and reviewed
  like any other bug report.
- Contributions that improve accessibility are welcome — see
  [CONTRIBUTING.md](CONTRIBUTING.md).

## What the site currently does

- Uses semantic HTML landmarks (`header`, `nav`, `main`, `footer`) and proper
  heading hierarchy.
- Presents the full ledger as a real table with a caption and scoped column
  headers, so the numbers are readable as text and not only as graphics.
- Gives the interactive line chart `role="img"` with a descriptive `aria-label`
  that summarizes the series and latest combined value.
- Provides keyboard-operable chart series buttons with `aria-pressed` state.
- Announces comparison results through a polite live region (`aria-live`).
- Supports keyboard navigation with visible focus styles.
- Respects `prefers-reduced-motion` for visitors who prefer less animation.
- Uses self-contained HTML, CSS, and JavaScript with embedded fonts and no
  tracking scripts. A `<noscript>` notice points to the raw data.

## Known limitations

- The interactive chart, comparison controls, ledger table, and snapshot archive
  require JavaScript. Without JavaScript, the `<noscript>` notice links to
  `data/history.json` and the GitHub repository, where the raw numbers and
  README are available.
- The line chart is a visual representation; exact values are available in the
  ledger table below it.
- Daily screenshots are PNG images with alt text summarizing the values, but
  they cannot convey every visual detail.
- The site has not been independently audited, so some WCAG 2.1 AA criteria may
  not be fully met yet.
- Linked third-party websites, including the GitWorth site, follow their own
  accessibility practices, which we cannot control.

## Supported environments

The dashboard is tested in current desktop and mobile versions of major browsers
(Chrome, Edge, Firefox, and Safari). It should work in other modern browsers
that support ES6 JavaScript and CSS custom properties.

## Reporting an accessibility barrier

If something on the dashboard, in the README, or in the contribution process
creates a barrier for you, please tell us:

- Open an issue using the **Report an accessibility barrier** template, or
- Email **kevxcode@gmail.com** with the page or URL, what you tried to do, what
  happened, and what would have helped. Please do not include sensitive personal
  information in public issues.

We review accessibility reports as soon as we can and welcome suggestions for
how to remove the barrier.

[wcag]: https://www.w3.org/TR/WCAG21/
