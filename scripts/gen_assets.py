#!/usr/bin/env python3
"""Generate the SVG assets for the GitHub profile README.

Everything here is deterministic: same input -> byte-identical output.
Run `python3 scripts/gen_assets.py` from the repo root, or let the
`assets` GitHub Action do it on a schedule.

Optional env:
  NOW_TEXT   text shown in the "now bar" (default: a sensible fallback)
  NOW_DATE   date stamped on the now bar (default: today, UTC)
"""

from __future__ import annotations

import datetime as dt
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

NAME = "oooooohmygad"
MONO = "'JetBrains Mono','SF Mono',ui-monospace,Menlo,Consolas,monospace"
SANS = "'Inter','PingFang SC','Hiragino Sans GB','Helvetica Neue',Arial,sans-serif"

DEFAULT_NOW = "Building Polaris \u00b7 learning Swift concurrency \u00b7 riding a ZEEHO"


class Theme:
    def __init__(self, dark: bool) -> None:
        self.dark = dark
        if dark:
            self.bg0, self.bg1 = "#0a0e1a", "#151d33"
            self.ink = "#e7eefb"
            self.muted = "#8fa3c4"
            self.grid = "#ffffff"
            self.grid_op = "0.045"
            self.card = "#111a2e"
            self.card_stroke = "#243352"
            self.glow1, self.glow2 = "#6d5efc", "#22d3ee"
            self.accent1, self.accent2 = "#8b7bff", "#34e0d0"
        else:
            self.bg0, self.bg1 = "#ffffff", "#eef3fc"
            self.ink = "#0b1220"
            self.muted = "#54658a"
            self.grid = "#0b1220"
            self.grid_op = "0.05"
            self.card = "#f7f9ff"
            self.card_stroke = "#dbe4f5"
            self.glow1, self.glow2 = "#7c6cff", "#22c3dd"
            self.accent1, self.accent2 = "#5b4bdb", "#0e9f96"

    @property
    def suffix(self) -> str:
        return "" if self.dark else "-light"


def _bars(x0: int, base: int, width: int, count: int, th: Theme) -> str:
    """Equalizer-style bars; heights follow a smooth pseudo-random curve."""
    out = []
    step = width / count
    bar_w = step * 0.52
    heights = [
        26, 44, 68, 92, 64, 38, 58, 96, 120, 88, 52, 34,
        46, 74, 104, 132, 100, 62, 40, 56, 84, 60, 36, 22,
    ]
    peak = max(heights)
    for i in range(count):
        h = heights[i % len(heights)]
        x = x0 + i * step
        y = base - h
        t = h / peak
        color = _mix(th.accent2, th.accent1, t)
        op = 0.42 + 0.58 * t
        out.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h}" '
            f'rx="{bar_w / 2:.1f}" fill="{color}" opacity="{op:.2f}"/>'
        )
    return "\n    ".join(out)


def _mix(c1: str, c2: str, t: float) -> str:
    """Linear blend between two #rrggbb colors."""
    a = tuple(int(c1[i : i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(c2[i : i + 2], 16) for i in (1, 3, 5))
    r, g, bl = (round(a[k] + (b[k] - a[k]) * t) for k in range(3))
    return f"#{r:02x}{g:02x}{bl:02x}"


def banner(th: Theme) -> str:
    W, H = 1280, 340
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME} banner">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{th.bg0}"/>
      <stop offset="1" stop-color="{th.bg1}"/>
    </linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{th.ink}"/>
      <stop offset="1" stop-color="{th.accent1}"/>
    </linearGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{th.accent1}"/>
      <stop offset="1" stop-color="{th.accent2}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{th.grid}" stroke-opacity="{th.grid_op}" stroke-width="1"/>
    </pattern>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="70"/>
    </filter>
  </defs>

  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>
  <circle cx="1180" cy="20" r="190" fill="{th.glow1}" opacity="0.22" filter="url(#blur)"/>
  <circle cx="240" cy="330" r="170" fill="{th.glow2}" opacity="0.16" filter="url(#blur)"/>

  <text x="72" y="118" font-family="{MONO}" font-size="20" letter-spacing="5" fill="{th.muted}">HELLO, WORLD</text>

  <text x="70" y="196" font-family="{MONO}" font-size="60" font-weight="700" fill="url(#name)" letter-spacing="-1">{NAME}</text>

  <rect x="72" y="222" width="300" height="3" rx="1.5" fill="url(#rule)"/>

  <text x="72" y="272" font-family="{SANS}" font-size="24" fill="{th.ink}" opacity="0.92">iOS \u00b7 SwiftUI engineer \u00b7 open-source tinkerer</text>

  <g>
    {_bars(918, 258, 300, 24, th)}
  </g>
</svg>
"""


def bubble(th: Theme) -> str:
    W, H = 760, 136
    bh = 114  # bubble body height (tail lives below it, inside the viewBox)
    bx0, bx1 = 62, 92  # tail mouth
    tip = 66  # tail tip x
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Quote">
  <defs>
    <linearGradient id="b" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{th.card}"/>
      <stop offset="1" stop-color="{th.bg1}"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{th.accent1}"/>
      <stop offset="1" stop-color="{th.accent2}"/>
    </linearGradient>
  </defs>
  <rect x="1.5" y="1.5" width="{W - 3}" height="{bh}" rx="22" fill="url(#b)" stroke="{th.card_stroke}" stroke-width="3"/>
  <path d="M{bx0} {bh - 2} L{bx1} {bh - 2} L{tip} {H - 4} Z" fill="url(#b)"/>
  <path d="M{bx0 + 1.5} {bh} L{tip} {H - 4} M{bx1 - 1.5} {bh} L{tip} {H - 4}" fill="none" stroke="{th.card_stroke}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="{bx0 + 3}" y="{bh - 6}" width="{bx1 - bx0 - 6}" height="10" fill="url(#b)"/>
  <rect x="34" y="30" width="4" height="56" rx="2" fill="url(#accent)"/>
  <text x="58" y="56" font-family="{SANS}" font-size="25" font-weight="600" fill="{th.ink}">\u591f\u575a\u5b9a\u591f\u52aa\u529b\uff0c\u5927\u95e8\u81ea\u7136\u4f1a\u6709\u4eba\u5f00</text>
  <text x="58" y="92" font-family="{SANS}" font-size="21" fill="{th.muted}">\u522b\u6015\u6ca1\u4eba\u8d4f\u8bc6\uff0c\u5c31\u50cf\u4e09\u5341\u5c81\u7684\u68b5\u9ad8\u3002</text>
</svg>
"""


def now_bar(th: Theme, text: str, stamp: str) -> str:
    W, H = 1280, 64
    # Keep the line inside the bar: budget for the label, the date stamp and padding.
    limit = 70
    text = " ".join(text.split())
    if len(text) > limit:
        cut = text[: limit - 1]
        space = cut.rfind(" ")
        if space > limit - 18:  # snap back to the last word boundary when close
            cut = cut[:space]
        text = cut.rstrip(" ,.;:-\u00b7") + "\u2026"
    esc = (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Now">
  <defs>
    <linearGradient id="n" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{th.card}"/>
      <stop offset="1" stop-color="{th.bg1}"/>
    </linearGradient>
    <radialGradient id="dot">
      <stop offset="0" stop-color="{th.accent2}"/>
      <stop offset="1" stop-color="{th.accent2}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="{H // 2}" fill="url(#n)" stroke="{th.card_stroke}" stroke-width="3"/>
  <circle cx="46" cy="{H // 2}" r="18" fill="url(#dot)" opacity="0.75"/>
  <circle cx="46" cy="{H // 2}" r="6" fill="{th.accent2}"/>
  <text x="76" y="{H // 2 + 8}" font-family="{MONO}" font-size="20" font-weight="700" letter-spacing="3" fill="{th.accent1}">NOW</text>
  <text x="146" y="{H // 2 + 8}" font-family="{SANS}" font-size="21" fill="{th.ink}" opacity="0.92">{esc}</text>
  <text x="{W - 28}" y="{H // 2 + 7}" text-anchor="end" font-family="{MONO}" font-size="16" fill="{th.muted}" opacity="0.8">{stamp}</text>
</svg>
"""


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    now_text = os.environ.get("NOW_TEXT", DEFAULT_NOW).strip() or DEFAULT_NOW
    stamp = os.environ.get("NOW_DATE") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    written = []
    for dark in (True, False):
        th = Theme(dark)
        for stem, payload in (
            ("banner", banner(th)),
            ("bubble", bubble(th)),
            ("now-bar", now_bar(th, now_text, stamp)),
        ):
            path = ASSETS / f"{stem}{th.suffix}.svg"
            path.write_text(payload, encoding="utf-8")
            written.append(path)

    for p in written:
        print(f"wrote {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
