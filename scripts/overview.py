#!/usr/bin/env python3
"""Render assets/overview.svg from data/history.json."""
from __future__ import annotations

import base64
import html
import io
import math
from datetime import date
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent / "fonts"

BG1, BG2 = "#143D2E", "#0C2B21"
GOLD, GOLD_L, GOLD_D = "#D9A13B", "#F0C56A", "#B98A2E"
CREAM, CREAM2, MUTED = "#F8F1E1", "#EDE4D0", "#A9B8AE"
RED, RED_L = "#C21F2F", "#F06972"
GREEN_L = "#8FD3A8"
PANEL = "#0E2F24"


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def money(v):
    return f"${v:,.0f}"


def plus_money(v):
    return f"+${v:,}" if v >= 0 else f"-${abs(v):,}"


def subset_font(path: Path, text: str) -> str:
    font = TTFont(path)
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    opts.desubroutinize = True
    sub = Subsetter(options=opts)
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def font_css(text: str) -> str:
    defs = [
        ("Anton", "400", "anton.woff2"),
        ("Space Grotesk", "500", "spacegrotesk500.woff2"),
        ("Space Grotesk", "700", "spacegrotesk700.woff2"),
        ("JetBrains Mono", "500", "jetbrains500.woff2"),
        ("JetBrains Mono", "700", "jetbrains700.woff2"),
        ("Great Vibes", "400", "greatvibes.woff2"),
    ]
    out = []
    for fam, wt, fn in defs:
        b64 = subset_font(FONT_DIR / fn, text)
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{wt};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    return "".join(out)


def labelled_indices(n: int, max_labels: int) -> set[int]:
    """All indices while they fit, otherwise the first, last and evenly spaced ones."""
    if n <= max_labels:
        return set(range(n))
    step = (n - 1) / (max_labels - 1)
    return {round(k * step) for k in range(max_labels)}


def render_overview(history: dict) -> str:
    days = history["days"]
    labels = [f"Day {d['day']}" for d in days]
    kevx = [int(d["values"]["kevxcode"]["total"]) for d in days]
    cool = [int(d["values"]["kevindepro10-cool"]["total"]) for d in days]
    kevx_pct = [d["values"]["kevxcode"]["percent"] for d in days]
    cool_pct = [d["values"]["kevindepro10-cool"]["percent"] for d in days]
    comb = [a + b for a, b in zip(kevx, cool)]

    first_num = days[0]["day"]
    last_num = days[-1]["day"]
    comb_delta = comb[-1] - comb[0]
    comb_pct = comb_delta / comb[0] * 100 if comb[0] else 0.0
    kevx_delta = kevx[-1] - kevx[0]
    cool_delta = cool[-1] - cool[0]

    if comb_delta > 0:
        delta_txt = f"UP {money(comb_delta)} (+{comb_pct:.1f}%) SINCE DAY {first_num}"
    elif comb_delta < 0:
        delta_txt = f"DOWN {money(abs(comb_delta))} ({comb_pct:.1f}%) SINCE DAY {first_num}"
    else:
        delta_txt = f"UNCHANGED SINCE DAY {first_num}"

    kevx_card_sub = f"{kevx_pct[-1].upper()} OF TORVALDS · {plus_money(kevx_delta)}"
    cool_card_sub = f"{cool_pct[-1].upper()} OF TORVALDS · {plus_money(cool_delta)}"

    W, H = 1240, 640
    PX0, PX1 = 190, 1090
    PY_TOP, PY_BOT = 306, 556
    vmax = max(35000, math.ceil(max(comb) / 5000) * 5000)

    def x_at(i: int) -> float:
        return PX0 + (PX1 - PX0) * i / (len(days) - 1) if len(days) > 1 else (PX0 + PX1) / 2

    def y_at(v: float) -> float:
        return PY_BOT - (v / vmax) * (PY_BOT - PY_TOP)

    grid_values = list(range(0, vmax + 1, 10000))
    grid_labels = ["$0" if v == 0 else f"${v // 1000}K" for v in grid_values]

    texts = [
        "01", "BALANCE LEDGER", "the numbers so far",
        "@KEVXCODE + @KEVINDEPRO10-COOL",
        f"DAY {first_num} → DAY {last_num} SNAPSHOTS",
        f"COMBINED VALUE · LATEST SNAPSHOT (DAY {last_num})",
        money(comb[-1]), delta_txt,
        f"from {money(comb[0])} on Day {first_num} to {money(comb[-1])} on Day {last_num}",
        "@KEVXCODE", "@KEVINDEPRO10-COOL", money(kevx[-1]), money(cool[-1]),
        kevx_card_sub, cool_card_sub, "COMBINED",
        "VALUES IN USD · GITWORTH ESTIMATES", *grid_labels,
        *[lbl.upper() for lbl in labels],
        "SOURCE: DAILY GITWORTH SCREENSHOTS · ESTIMATES ONLY, NOT FINANCIAL ADVICE",
        "KEVXCODE / BALANCE LEDGER / 01",
        *[money(v) for v in comb + kevx + cool],
    ]

    parts = []
    # Header
    parts.append(f'<text x="48" y="86" class="a" font-size="66" fill="{RED_L}">01</text>')
    parts.append(f'<text x="146" y="84" class="a" font-size="52" fill="{CREAM}">BALANCE LEDGER</text>')
    parts.append(f'<text x="562" y="82" class="v" font-size="38" fill="{GOLD_L}">the numbers so far</text>')
    parts.append(
        f'<text x="1192" y="58" class="mb" font-size="12" fill="{GOLD_L}" text-anchor="end" '
        f'letter-spacing="1.4">@KEVXCODE + @KEVINDEPRO10-COOL</text>'
    )
    parts.append(
        f'<text x="1192" y="78" class="m" font-size="12" fill="{MUTED}" text-anchor="end" '
        f'letter-spacing="1.4">DAY {first_num} → DAY {last_num} SNAPSHOTS</text>'
    )
    parts.append(f'<path d="M48 104H1192" stroke="{GOLD}" stroke-width="1.6" opacity="0.5"/>')

    # Headline combined
    parts.append(
        f'<text x="52" y="140" class="mb" font-size="11.5" fill="{GOLD_L}" letter-spacing="1.5">'
        f'COMBINED VALUE · LATEST SNAPSHOT (DAY {last_num})</text>'
    )
    parts.append(f'<text x="48" y="216" class="a" font-size="86" fill="{CREAM}">{money(comb[-1])}</text>')
    parts.append(f'<text x="390" y="180" class="gb" font-size="17" fill="{GREEN_L}">{delta_txt}</text>')
    parts.append(
        f'<text x="390" y="202" class="m" font-size="11.5" fill="{MUTED}" letter-spacing="0.2">'
        f'from {money(comb[0])} on Day {first_num} to {money(comb[-1])} on Day {last_num}</text>'
    )

    # Account cards (right)
    def card(x, y, w, h, color, handle, value, sub):
        p = []
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PANEL}" opacity="0.9"/>')
        p.append(
            f'<rect x="{x + 0.75}" y="{y + 0.75}" width="{w - 1.5}" height="{h - 1.5}" rx="7.5" '
            f'fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="0.35"/>'
        )
        p.append(f'<circle cx="{x + 19}" cy="{y + 24}" r="4" fill="{color}"/>')
        p.append(
            f'<text x="{x + 30}" y="{y + 28}" class="mb" font-size="11.5" fill="{color}" '
            f'letter-spacing="1.1">{handle}</text>'
        )
        p.append(f'<text x="{x + 16}" y="{y + 66}" class="a" font-size="38" fill="{CREAM}">{value}</text>')
        p.append(
            f'<text x="{x + 16}" y="{y + 86}" class="m" font-size="9.5" fill="{MUTED}" '
            f'letter-spacing="0.3">{sub}</text>'
        )
        return "".join(p)

    parts.append(card(756, 118, 208, 100, RED_L, "@KEVXCODE", money(kevx[-1]), kevx_card_sub))
    parts.append(card(978, 118, 214, 100, GREEN_L, "@KEVINDEPRO10-COOL", money(cool[-1]), cool_card_sub))

    # Chart legend row
    parts.append(f'<circle cx="62" cy="264" r="4.5" fill="{GOLD_L}"/>')
    parts.append(f'<text x="74" y="268" class="mb" font-size="10.5" fill="{CREAM}" letter-spacing="1.2">COMBINED</text>')
    parts.append(f'<circle cx="178" cy="264" r="4.5" fill="{RED_L}"/>')
    parts.append(f'<text x="190" y="268" class="mb" font-size="10.5" fill="{CREAM}" letter-spacing="1.2">@KEVXCODE</text>')
    parts.append(f'<circle cx="312" cy="264" r="4.5" fill="{GREEN_L}"/>')
    parts.append(
        f'<text x="324" y="268" class="mb" font-size="10.5" fill="{CREAM}" letter-spacing="1.2">@KEVINDEPRO10-COOL</text>'
    )
    parts.append(
        f'<text x="1192" y="268" class="m" font-size="10" fill="{MUTED}" text-anchor="end" '
        f'letter-spacing="1.1">VALUES IN USD · GITWORTH ESTIMATES</text>'
    )

    # Grid lines + y labels
    for val, label in zip(grid_values, grid_labels):
        y = y_at(val)
        dash = ' stroke-dasharray="2 6"' if 0 < val < vmax else ""
        parts.append(
            f'<path d="M{PX0 - 14} {fmt(y)}H{PX1 + 14}" stroke="{GOLD}" stroke-width="1" '
            f'opacity="{"0.35" if val == 0 else "0.16"}"{dash}/>'
        )
        parts.append(
            f'<text x="{PX0 - 26}" y="{fmt(y + 4)}" class="m" font-size="11" fill="{MUTED}" '
            f'text-anchor="end">{label}</text>'
        )

    # Combined area + lines
    comb_pts = [(x_at(i), y_at(v)) for i, v in enumerate(comb)]
    area = (
        f"M{fmt(comb_pts[0][0])} {fmt(comb_pts[0][1])} "
        + " ".join(f"L{fmt(x)} {fmt(y)}" for x, y in comb_pts[1:])
        + f" L{fmt(comb_pts[-1][0])} {fmt(PY_BOT)} L{fmt(comb_pts[0][0])} {fmt(PY_BOT)} Z"
    )
    parts.append(f'<path d="{area}" fill="url(#area)"/>')
    parts.append(
        f'<polyline points="{" ".join(f"{fmt(x)},{fmt(y)}" for x, y in comb_pts)}" fill="none" '
        f'stroke="{GOLD_L}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"/>'
    )

    for data, color in ((cool, GREEN_L), (kevx, RED_L)):
        pts = [(x_at(i), y_at(v)) for i, v in enumerate(data)]
        parts.append(
            f'<polyline points="{" ".join(f"{fmt(x)},{fmt(y)}" for x, y in pts)}" fill="none" '
            f'stroke="{color}" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round" opacity="0.95"/>'
        )

    def marker(x, y, color, r, glow=False):
        out = []
        if glow:
            out.append(f'<circle class="tw n2" cx="{fmt(x)}" cy="{fmt(y)}" r="16" fill="{GOLD_L}" opacity="0.12"/>')
        out.append(
            f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{BG2}" stroke="{color}" stroke-width="2.2"/>'
        )
        return "".join(out)

    label_idx = sorted(labelled_indices(len(days), 8))
    last_i = len(days) - 1

    # Combined markers + labels above
    for i, (x, y) in enumerate(comb_pts):
        parts.append(marker(x, y, GOLD_L, 5.4, glow=(i == last_i)))
    for i in label_idx:
        x, y = comb_pts[i]
        anchor = 'text-anchor="end"' if i == last_i else 'text-anchor="middle"'
        parts.append(
            f'<text x="{fmt(x)}" y="{fmt(y - 15)}" class="mb" font-size="13" fill="{GOLD_L}" '
            f'{anchor}>{money(comb[i])}</text>'
        )

    # cool markers + labels
    for i, v in enumerate(cool):
        parts.append(marker(x_at(i), y_at(v), GREEN_L, 3.8))
    for i in label_idx:
        x, y = x_at(i), y_at(cool[i])
        anchor = 'text-anchor="end"' if i == last_i else 'text-anchor="middle"'
        parts.append(
            f'<text x="{fmt(x)}" y="{fmt(y - 12)}" class="m" font-size="11" fill="{GREEN_L}" '
            f'{anchor}>{money(cool[i])}</text>'
        )

    # kevx markers + labels
    for i, v in enumerate(kevx):
        parts.append(marker(x_at(i), y_at(v), RED_L, 3.8))
    for i in label_idx:
        x, y = x_at(i), y_at(kevx[i])
        anchor = 'text-anchor="end"' if i == last_i else 'text-anchor="middle"'
        parts.append(
            f'<text x="{fmt(x)}" y="{fmt(y - 12)}" class="m" font-size="11" fill="{RED_L}" '
            f'{anchor}>{money(kevx[i])}</text>'
        )

    # X labels
    axis_idx = labelled_indices(len(days), 12)
    for i, day_label in enumerate(labels):
        x = x_at(i)
        parts.append(f'<path d="M{fmt(x)} {PY_BOT}V{PY_BOT + 5}" stroke="{GOLD}" stroke-width="1" opacity="0.5"/>')
        if i in axis_idx:
            parts.append(
                f'<text x="{fmt(x)}" y="{PY_BOT + 24}" class="mb" font-size="11" fill="{CREAM}" '
                f'text-anchor="middle" letter-spacing="1.2">{day_label.upper()}</text>'
            )
    first_date = date.fromisoformat(days[0]["date"])
    date_label = f"{first_date.day} {first_date.strftime('%b').upper()} {first_date.year}"
    parts.append(
        f'<text x="{fmt(x_at(0))}" y="{PY_BOT + 42}" class="m" font-size="9.5" fill="{MUTED}" '
        f'text-anchor="middle" letter-spacing="0.6">{date_label}</text>'
    )

    # Footer
    parts.append(f'<path d="M48 604H1192" stroke="{GOLD}" stroke-width="1.2" opacity="0.35"/>')
    parts.append(
        f'<text x="48" y="625" class="m" font-size="9.5" fill="{MUTED}" letter-spacing="1">'
        f'SOURCE: DAILY GITWORTH SCREENSHOTS · ESTIMATES ONLY, NOT FINANCIAL ADVICE</text>'
    )
    parts.append(
        f'<text x="1192" y="625" class="mb" font-size="9.5" fill="{MUTED}" text-anchor="end" '
        f'letter-spacing="1.1">KEVXCODE / BALANCE LEDGER / 01</text>'
    )

    if comb_delta >= 0:
        aria_change = f"+{money(comb_delta)}, +{comb_pct:.1f}%"
        aria_verb = "rose"
    else:
        aria_change = f"-{money(abs(comb_delta))}, {comb_pct:.1f}%"
        aria_verb = "fell"
    aria = (
        f"GitHub Balance Tracker — combined GitWorth estimate {aria_verb} from {money(comb[0])} "
        f"on Day {first_num} to {money(comb[-1])} on Day {last_num} ({aria_change}). "
        f"@kevxcode: {', '.join(money(v) for v in kevx)}. "
        f"@kevindepro10-cool: {', '.join(money(v) for v in cool)}. "
        f"Estimate only, not financial advice."
    )

    all_text = (
        "".join(texts)
        + "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz .,:;-_/&$+%()·—→↗|"
        + date_label
    )
    css = (
        ".a{font-family:'Anton',Impact,'Arial Narrow',sans-serif;font-weight:400}"
        ".g{font-family:'Space Grotesk','Segoe UI',Arial,sans-serif;font-weight:500}"
        ".gb{font-family:'Space Grotesk','Segoe UI',Arial,sans-serif;font-weight:700}"
        ".m{font-family:'JetBrains Mono','Cascadia Code',Consolas,monospace;font-weight:500}"
        ".mb{font-family:'JetBrains Mono','Cascadia Code',Consolas,monospace;font-weight:700}"
        ".v{font-family:'Great Vibes','Segoe Script',cursive;font-weight:400}"
        "@keyframes tw{0%,100%{opacity:.1}50%{opacity:.45}}.tw{animation:tw 2.8s ease-in-out infinite}"
        ".n2{animation-delay:-1.1s}"
    ) + font_css(all_text)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'fill="none" role="img" aria-label="{esc(aria)}">',
        f"<defs><style>{css}</style>",
        f'<radialGradient id="bg" cx="50%" cy="0%" r="110%">'
        f'<stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></radialGradient>',
        f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{GOLD_L}" stop-opacity="0.26"/>'
        f'<stop offset="1" stop-color="{GOLD_L}" stop-opacity="0.02"/></linearGradient>',
        '<pattern id="dots" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<circle cx="15" cy="15" r="1.1" fill="#FFFFFF" opacity="0.055"/></pattern>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="none" stroke="{GOLD}" stroke-width="2" opacity="0.5"/>',
        f'<path d="M23 16H16V23" fill="none" stroke="{GOLD_D}" stroke-width="1.2"/>',
        f'<path d="M{W - 23} 16H{W - 16}V23" fill="none" stroke="{GOLD_D}" stroke-width="1.2"/>',
        f'<path d="M23 {H - 16}H16V{H - 23}" fill="none" stroke="{GOLD_D}" stroke-width="1.2"/>',
        f'<path d="M{W - 23} {H - 16}H{W - 16}V{H - 23}" fill="none" stroke="{GOLD_D}" stroke-width="1.2"/>',
    ] + parts + ["</svg>"]
    return "\n".join(svg) + "\n"


def main() -> None:
    import json

    root = Path(__file__).resolve().parent.parent
    history = json.loads((root / "data" / "history.json").read_text(encoding="utf-8"))
    out = root / "assets" / "overview.svg"
    out.write_text(render_overview(history), encoding="utf-8", newline="\n")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
