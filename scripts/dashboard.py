#!/usr/bin/env python3
"""Render the GitHub Pages dashboard in docs/ from data/history.json.

The dashboard is a single self-contained HTML file with embedded fonts and a
snapshot of the data. It also fetches docs/data/history.json at runtime, so the
page picks up newer data even if the HTML itself was cached.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY_PATH = ROOT / "data" / "history.json"
DOCS = ROOT / "docs"
SCRIPTS = Path(__file__).resolve().parent
TEMPLATE_PATH = SCRIPTS / "dashboard_template.html"
FONTS = {
    "__FONT_ANTON__": "anton.woff2",
    "__FONT_SPACE_500__": "spacegrotesk500.woff2",
    "__FONT_SPACE_700__": "spacegrotesk700.woff2",
    "__FONT_JETBRAINS_500__": "jetbrains500.woff2",
    "__FONT_JETBRAINS_700__": "jetbrains700.woff2",
}


def _font_b64(filename: str) -> str:
    return base64.b64encode((SCRIPTS / "fonts" / filename).read_bytes()).decode("ascii")


def render_dashboard(history: dict) -> str:
    html = TEMPLATE_PATH.read_text(encoding="utf-8")
    for placeholder, filename in FONTS.items():
        html = html.replace(placeholder, _font_b64(filename))
    data = json.dumps(history, ensure_ascii=False, separators=(",", ":"))
    return html.replace("__HISTORY_JSON__", data.replace("</", "<\\/"))


def write_dashboard(history: dict | None = None) -> Path:
    if history is None:
        history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    DOCS.mkdir(parents=True, exist_ok=True)
    out = DOCS / "index.html"
    out.write_text(render_dashboard(history), encoding="utf-8", newline="\n")

    data_dir = DOCS / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "history.json").write_text(
        json.dumps(history, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (DOCS / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    return out


def main() -> None:
    out = write_dashboard()
    print(f"wrote {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
