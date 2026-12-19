#!/usr/bin/env python3
"""Generate all 26 native 2880x1800 (16:10) framed WebP wallpapers for
"Tokyo Night Reborn — Anime Edition" (`tokyo-night-reborn`) Omarchy 4.6+ theme.

Architecture (matching the Techaeris Omarchy 4.6+ lineup: Chicago, Imperial Trooper, Retro Arcade):
  - Strict aspect-ratio containment: zero stretching, squishing, or cropping of
    any source anime artwork.
  - Tokyo Indigo (#1a1b26) & Midnight Alley (#16161e) cyber-editorial canvas
    with faint drafting gridlines and soft neon blue/violet ambient atmosphere,
    settling cleanly to exact #1a1b26 along the outer 48px perimeter on all four
    sides for seamless multi-monitor edge extension via scripts/adapt-wallpapers.sh.
  - Sleek cyber-HUD outer perimeter rails strictly outside the artwork aperture
    with Neon Blue (#7aa2f7), Electric Cyan (#7dcfff), Cyber Violet (#bb9af7),
    and Sakura Red (#f7768e) corner brackets & registration pips.
  - 20 Alternating Offset Left/Right Anime Editorial Plates
    (`tokyo-anime-01.webp` .. `tokyo-anime-20.webp`, Odd = Art Left / Branding Right,
    Even = Branding Left / Art Right) featuring the Tokyo Torii & Tower Crest,
    katakana/kanji accent (`東京ナイト // リボーン`), bold `TOKYO NIGHT` display
    typography, plate title, and cyber HUD spec bar with Tokyo Night color swatches.
  - 6 Centered Showcase Hero Plates (`tokyo-anime-21.webp` .. `tokyo-anime-26.webp`)
    for panoramic centerpiece views with centered branding below the frame.
  - Output: crisp WebP (-quality 82, stripped EXIF/ICC metadata) plus README
    preview thumbnails and hero banner in assets/.

Usage:
  uv run --with pillow --with numpy python3 scripts/generate-wallpapers.py \
      --source-dir ./source-art \
      --output-dir backgrounds \
      --assets-dir assets
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 2880
HEIGHT = 1800
WEBP_QUALITY = 82

# Stock Omarchy Tokyo Night Palette
TOKYO_INDIGO = (26, 27, 38)        # #1a1b26 — Primary background & outer 48px margin
MIDNIGHT_ALLEY = (22, 22, 30)      # #16161e — Dark / secondary surface
SELECTION_SLATE = (41, 46, 66)     # #292e42 — Selection / subtle rail fill
RAISED_SURFACE = (65, 72, 104)     # #414868 — Raised surface / structural frame
LAVENDER_FOG = (169, 177, 214)     # #a9b1d6 — Primary foreground
MOONLIT_MIST = (192, 202, 245)     # #c0caf5 — Bright foreground
MUTED_INDIGO = (86, 95, 137)       # #565f89 — Muted metadata
NEON_BLUE = (122, 162, 247)        # #7aa2f7 — Primary accent / blue
ELECTRIC_CYAN = (125, 207, 255)    # #7dcfff — Bright cyan
CYBER_VIOLET = (187, 154, 247)     # #bb9af7 — Bright magenta / violet
SAKURA_RED = (247, 118, 142)       # #f7768e — Red / sakura highlight

HEX_BG = "#1a1b26"
HEX_DARK = "#16161e"
HEX_SEL = "#292e42"
HEX_RAISED = "#414868"
HEX_FG = "#a9b1d6"
HEX_BRIGHT = "#c0caf5"
HEX_MUTED = "#565f89"
HEX_BLUE = "#7aa2f7"
HEX_CYAN = "#7dcfff"
HEX_VIOLET = "#bb9af7"
HEX_RED = "#f7768e"

TITLE_MAIN = "TOKYO NIGHT"
SUBTITLE_TEXT = "REBORN  //  ANIME EDITION"
JP_SUBTITLE = "東京ナイト  //  リボーン"
COORDS_TEXT = "35.6762° N  •  139.6503° E"
BUILT_BY_TEXT = "built by TECHAERIS"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

# Scene labels & sector codes ordered to match natural_key(source_dir)
SCENE_META: list[tuple[str, str]] = [
    ("SHIBUYA CENTER-GAI // PROMENADE",  "TNR-01 // SHIBUYA"),
    ("KABUKICHO // NEON CROSSWALK",      "TNR-02 // KABUKI"),
    ("MINATO-KU // TOKYO TOWER AVE",     "TNR-03 // MINATO"),
    ("KABUKICHO // RAIN BOULEVARD",      "TNR-04 // RAIN"),
    ("GINZA // MIDNIGHT BOULEVARD",      "TNR-05 // GINZA"),
    ("ASAKUSA // QUIET LANTERN ALLEY",   "TNR-06 // ASAKUSA"),
    ("KABUKICHO // ICHIBANGAI ARCH",     "TNR-07 // TAXI"),
    ("SHIBUYA // VIOLET KARAOKE CANYON", "TNR-08 // VIOLET"),
    ("SHINJUKU // MIDNIGHT RAIN GLOW",   "TNR-09 // NIGHT"),
    ("SHIBUYA 109 // NEON SCRAMBLE",     "TNR-10 // 109"),
    ("OMOIDE YOKOCHO // LANTERN ALLEY",  "TNR-11 // ALLEY"),
    ("TOKYO // MISTY RAIL CROSSING",     "TNR-12 // RAIL"),
    ("SHINJUKU // IZAKAYA REFLECTIONS",  "TNR-13 // IZAKAYA"),
    ("SHIBUYA // SCRAMBLE INTERSECTION", "TNR-14 // DRIFT"),
    ("SHIBUYA // MIDNIGHT JDM MEET",     "TNR-15 // STREET"),
    ("TOKYO // OVERPASS NIGHT DRIFT",    "TNR-16 // TOUGE"),
    ("SHINJUKU EAST // NEON CANYON",     "TNR-17 // EAST"),
    ("SHINJUKU // CRIMSON CHOCHIN",      "TNR-18 // CHOCHIN"),
    ("AKIHABARA // TOKYO RADIO ARCADE",  "TNR-19 // AKIBA"),
    ("SHIBUYA HYAKKENDANA // SIGNAGE",   "TNR-20 // NEON"),
]

# 1-based source indices featured in the 6 Centered Showcase Hero Plates (21..26)
SHOWCASE_SOURCE_INDICES = [1, 7, 10, 11, 17, 19]


@dataclass(frozen=True)
class PlateJob:
    plate_num: int
    src_path: Path
    layout: str  # "offset_left", "offset_right", "showcase"
    stage_label: str
    sector_code: str


def natural_key(path: Path) -> tuple[int, list[int | str]]:
    """Put MAIN.* first as 01, then natural-sort remaining filenames."""
    priority = 0 if path.stem.upper() == "MAIN" else 1
    parts: list[int | str] = [
        int(tok) if tok.isdigit() else tok.lower()
        for tok in re.split(r"(\d+)", path.name)
    ]
    return (priority, parts)


def resolve_font_path(candidates: list[str], fallback_pattern: str) -> str:
    for name in candidates:
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}\n%{family}", name],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip().splitlines()
            if len(out) >= 2 and Path(out[0]).is_file():
                base = name.split(":")[0].lower()
                if base in out[1].lower():
                    return out[0]
        except Exception:
            continue
    return subprocess.check_output(
        ["fc-match", "-f", "%{file}", fallback_pattern],
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()


class FontBank:
    def __init__(self) -> None:
        self.display_bold = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=ExtraBold", "JetBrainsMono Nerd Font:style=Bold", "Adwaita Mono:weight=bold"],
            "monospace:bold",
        )
        self.sub_sans = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=SemiBold", "JetBrainsMono Nerd Font:style=Medium", "Adwaita Sans:weight=medium"],
            "sans:bold",
        )
        self.mono_med = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Regular", "Adwaita Mono:weight=regular"],
            "monospace",
        )
        self.mono_bold = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Bold", "Adwaita Mono:weight=bold"],
            "monospace:bold",
        )
        self.jp_bold = resolve_font_path(
            ["Noto Sans CJK JP:style=Bold", "Noto Sans CJK JP:style=Medium", "Noto Sans CJK JP"],
            "sans:lang=ja",
        )
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def get(self, kind: str, size: int) -> ImageFont.FreeTypeFont:
        key = (kind, size)
        if key not in self._cache:
            self._cache[key] = ImageFont.truetype(getattr(self, kind), size)
        return self._cache[key]


def measure_tracked(font: ImageFont.FreeTypeFont, text: str, tracking: float) -> float:
    if not text:
        return 0.0
    return sum(font.getlength(ch) + (tracking if i < len(text) - 1 else 0.0) for i, ch in enumerate(text))


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
    tracking: float = 0.0,
    align: str = "left",
) -> None:
    total_w = measure_tracked(font, text, tracking)
    x, y = pos
    if align == "center":
        x -= total_w / 2.0
    elif align == "right":
        x -= total_w
    cur_x = x
    for i, ch in enumerate(text):
        draw.text((cur_x, y), ch, font=font, fill=fill)
        cur_x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0.0)


def render_svg_image(svg_markup: str, width: int, height: int) -> Image.Image:
    proc = subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height)],
        input=svg_markup.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return Image.open(io.BytesIO(proc.stdout)).convert("RGBA")


# ---------------------------------------------------------------------------
# 1. Tokyo Indigo (#1a1b26) Cyber-Editorial Canvas
# ---------------------------------------------------------------------------

def make_tokyo_canvas(seed: int, layout: str, width: int = WIDTH, height: int = HEIGHT) -> Image.Image:
    """Create a Tokyo Indigo (#1a1b26) neon-cyber canvas with subtle technical
    gridlines and soft neon blue/violet ambient atmosphere, settling cleanly to
    exact #1a1b26 along the outer 48px perimeter for seamless multi-monitor edge
    extension via scripts/adapt-wallpapers.sh.
    """
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)

    edge_x = np.minimum(xx, width - 1 - xx)
    edge_y = np.minimum(yy, height - 1 - yy)
    edge_mask = np.clip((np.minimum(edge_x, edge_y) - 48.0) / 64.0, 0.0, 1.0)

    cx = 0.34 if layout == "offset_left" else (0.66 if layout == "offset_right" else 0.50)
    cy = 0.49 if layout != "showcase" else 0.42
    nx = (xx / width) - cx
    ny = (yy / height) - cy
    dist = np.sqrt((nx * 1.05) ** 2 + (ny * 1.2) ** 2)
    blue_lift = (np.clip(1.0 - dist / 0.85, 0.0, 1.0) ** 2.2) * edge_mask

    ecx = 0.78 if layout == "offset_left" else (0.22 if layout == "offset_right" else 0.50)
    ecy = 0.50 if layout != "showcase" else 0.80
    edist = np.sqrt(((xx / width) - ecx) ** 2 + ((yy / height) - ecy) ** 2)
    violet_glow = (np.clip(1.0 - edist / 0.58, 0.0, 1.0) ** 2.6) * edge_mask

    gx_maj = ((xx.astype(np.int32) % 80) == 0).astype(np.float32)
    gy_maj = ((yy.astype(np.int32) % 80) == 0).astype(np.float32)
    major_grid = np.maximum(gx_maj, gy_maj) * edge_mask

    gx_min = ((xx.astype(np.int32) % 20) == 0).astype(np.float32)
    gy_min = ((yy.astype(np.int32) % 20) == 0).astype(np.float32)
    minor_grid = np.maximum(gx_min, gy_min) * (1.0 - major_grid) * edge_mask

    grain = rng.normal(0.0, 1.0, size=(height, width)).astype(np.float32) * edge_mask

    r = TOKYO_INDIGO[0] + blue_lift * 6.0 + violet_glow * 8.5 + major_grid * 6.0 + minor_grid * 1.8 + grain
    g = TOKYO_INDIGO[1] + blue_lift * 8.5 + violet_glow * 5.5 + major_grid * 7.5 + minor_grid * 2.2 + grain
    b = TOKYO_INDIGO[2] + blue_lift * 15.0 + violet_glow * 14.0 + major_grid * 12.5 + minor_grid * 3.8 + grain

    arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    arr[:48, :, :] = TOKYO_INDIGO
    arr[-48:, :, :] = TOKYO_INDIGO
    arr[:, :48, :] = TOKYO_INDIGO
    arr[:, -48:, :] = TOKYO_INDIGO
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


# ---------------------------------------------------------------------------
# 2. Vector Tokyo Neon Torii Crest, Neon Divider & Cyber Spec Bar
# ---------------------------------------------------------------------------

def build_tokyo_crest_svg(size: int = 330) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 320 320">
  <defs>
    <linearGradient id="neonRim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{HEX_CYAN}"/>
      <stop offset="50%" stop-color="{HEX_BLUE}"/>
      <stop offset="100%" stop-color="{HEX_VIOLET}"/>
    </linearGradient>
    <linearGradient id="moonGlow" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{HEX_VIOLET}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{HEX_BLUE}" stop-opacity="0.06"/>
    </linearGradient>
  </defs>
  <polygon points="94,18 226,18 302,94 302,226 226,302 94,302 18,226 18,94"
           fill="{HEX_DARK}" fill-opacity="0.94" stroke="{HEX_RAISED}" stroke-width="2.4"/>
  <polygon points="101,28 219,28 292,101 292,219 219,292 101,292 28,219 28,101"
           fill="none" stroke="url(#neonRim)" stroke-width="1.2" stroke-opacity="0.65" stroke-dasharray="8 4"/>
  <path d="M 160 6 L 160 24 M 160 296 L 160 314 M 6 160 L 24 160 M 296 160 L 314 160"
        stroke="{HEX_CYAN}" stroke-width="2.2" stroke-linecap="square"/>
  <circle cx="160" cy="148" r="88" fill="none" stroke="{HEX_RAISED}" stroke-width="2.0"/>
  <circle cx="160" cy="148" r="78" fill="none" stroke="{HEX_BLUE}" stroke-width="1.1" stroke-opacity="0.72"/>
  <circle cx="160" cy="126" r="46" fill="url(#moonGlow)" stroke="{HEX_VIOLET}" stroke-width="1.2" stroke-opacity="0.7"/>
  <path d="M 160 70 L 164 102 L 172 138 L 182 180 L 138 180 L 148 138 L 156 102 Z"
        fill="{HEX_SEL}" stroke="{HEX_CYAN}" stroke-width="1.2" stroke-opacity="0.82"/>
  <line x1="160" y1="58" x2="160" y2="72" stroke="{HEX_RED}" stroke-width="2.0"/>
  <line x1="150" y1="126" x2="170" y2="126" stroke="{HEX_CYAN}" stroke-width="1.4"/>
  <line x1="143" y1="154" x2="177" y2="154" stroke="{HEX_BLUE}" stroke-width="1.4"/>
  <path d="M 86 116 Q 160 128 234 116 L 230 126 Q 160 137 90 126 Z"
        fill="{HEX_RED}" stroke="{HEX_BRIGHT}" stroke-width="0.9"/>
  <rect x="102" y="144" width="116" height="8" fill="{HEX_BLUE}" stroke="{HEX_CYAN}" stroke-width="0.8"/>
  <rect x="155" y="128" width="10" height="22" fill="{HEX_VIOLET}"/>
  <rect x="116" y="128" width="12" height="90" fill="{HEX_BG}" stroke="{HEX_CYAN}" stroke-width="1.6"/>
  <rect x="192" y="128" width="12" height="90" fill="{HEX_BG}" stroke="{HEX_CYAN}" stroke-width="1.6"/>
  <rect x="112" y="212" width="20" height="8" fill="{HEX_RAISED}"/>
  <rect x="188" y="212" width="20" height="8" fill="{HEX_RAISED}"/>
  <line x1="80" y1="224" x2="240" y2="224" stroke="url(#neonRim)" stroke-width="2.0"/>
  <line x1="108" y1="234" x2="212" y2="234" stroke="{HEX_VIOLET}" stroke-width="1.2" stroke-opacity="0.7"/>
  <text x="160" y="48" text-anchor="middle" font-family="monospace" font-size="9.5" font-weight="bold" letter-spacing="2.4" fill="{HEX_BRIGHT}">TOKYO // 35.68°N</text>
  <text x="160" y="278" text-anchor="middle" font-family="monospace" font-size="9.2" font-weight="bold" letter-spacing="2.2" fill="{HEX_CYAN}">REBORN // ANIME ED.</text>
</svg>"""


def build_neon_divider_svg(width: int = 360, height: int = 38) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 360 38">
  <defs>
    <linearGradient id="divGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{HEX_CYAN}" stop-opacity="0.1"/>
      <stop offset="30%" stop-color="{HEX_BLUE}"/>
      <stop offset="50%" stop-color="{HEX_CYAN}"/>
      <stop offset="70%" stop-color="{HEX_VIOLET}"/>
      <stop offset="100%" stop-color="{HEX_VIOLET}" stop-opacity="0.1"/>
    </linearGradient>
  </defs>
  <rect x="8" y="18" width="132" height="2" fill="url(#divGrad)"/>
  <rect x="220" y="18" width="132" height="2" fill="url(#divGrad)"/>
  <polygon points="180,6 192,19 180,32 168,19" fill="{HEX_DARK}" stroke="{HEX_CYAN}" stroke-width="1.8"/>
  <polygon points="180,12 186,19 180,26 174,19" fill="{HEX_RED}"/>
  <rect x="150" y="16" width="8" height="6" fill="{HEX_BLUE}"/>
  <rect x="202" y="16" width="8" height="6" fill="{HEX_VIOLET}"/>
</svg>"""


def build_spec_bar_svg(sector_code: str, plate_num: int, width: int = 700, height: int = 84) -> str:
    serial = f"PL-{plate_num:02d} // 2880x1800"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 700 84">
  <rect x="2" y="2" width="696" height="80" fill="{HEX_DARK}" fill-opacity="0.93" stroke="{HEX_RAISED}" stroke-width="1.8"/>
  <rect x="7" y="7" width="686" height="70" fill="none" stroke="{HEX_SEL}" stroke-width="1.0"/>
  <path d="M 2 18 L 2 2 L 18 2 M 682 2 L 698 2 L 698 18" fill="none" stroke="{HEX_CYAN}" stroke-width="2.2"/>
  <path d="M 2 66 L 2 82 L 18 82 M 682 82 L 698 82 L 698 66" fill="none" stroke="{HEX_VIOLET}" stroke-width="2.2"/>
  <g transform="translate(22, 20)">
    <path d="M 2 5 Q 19 9 36 5 L 35 10 Q 19 14 3 10 Z" fill="{HEX_RED}"/>
    <rect x="7" y="17" width="24" height="3.5" fill="{HEX_BLUE}"/>
    <rect x="10" y="10" width="4" height="32" fill="{HEX_CYAN}"/>
    <rect x="24" y="10" width="4" height="32" fill="{HEX_CYAN}"/>
  </g>
  <rect x="74" y="18" width="3" height="48" fill="{HEX_BLUE}"/>
  <line x1="94" y1="45" x2="436" y2="45" stroke="{HEX_RAISED}" stroke-width="1.3"/>
  <g stroke="{HEX_CYAN}" stroke-width="1.4">
    <line x1="114" y1="38" x2="114" y2="52"/>
    <line x1="154" y1="41" x2="154" y2="49"/>
    <line x1="194" y1="36" x2="194" y2="54"/>
    <line x1="234" y1="41" x2="234" y2="49"/>
    <line x1="274" y1="33" x2="274" y2="57"/>
    <line x1="314" y1="41" x2="314" y2="49"/>
    <line x1="354" y1="37" x2="354" y2="53"/>
    <line x1="394" y1="41" x2="394" y2="49"/>
  </g>
  <polygon points="274,25 280,32 268,32" fill="{HEX_VIOLET}"/>
  <text x="94" y="24" font-family="monospace" font-size="11.0" font-weight="bold" letter-spacing="1.8" fill="{HEX_FG}">INDIGO // #1A1B26 • BLUE // #7AA2F7</text>
  <text x="94" y="70" font-family="monospace" font-size="10.6" letter-spacing="1.6" fill="{HEX_CYAN}">CYAN // #7DCFFF • VIOLET // #BB9AF7</text>
  <line x1="454" y1="16" x2="454" y2="68" stroke="{HEX_RAISED}" stroke-width="1.2" stroke-dasharray="3 3"/>
  <text x="470" y="36" font-family="monospace" font-size="13.0" font-weight="bold" letter-spacing="1.4" fill="{HEX_BRIGHT}">{sector_code}</text>
  <text x="470" y="60" font-family="monospace" font-size="11.5" letter-spacing="1.2" fill="{HEX_FG}">{serial}</text>
  <rect x="666" y="17" width="10" height="10" fill="{HEX_BLUE}"/>
  <rect x="666" y="31" width="10" height="10" fill="{HEX_CYAN}"/>
  <rect x="666" y="45" width="10" height="10" fill="{HEX_VIOLET}"/>
  <rect x="666" y="59" width="10" height="10" fill="{HEX_RED}"/>
</svg>"""


# ---------------------------------------------------------------------------
# 3. Cyber-HUD Outer Perimeter Rails + Vertical Side Branding (Outside Art)
# ---------------------------------------------------------------------------

def draw_cyber_outer_rails(canvas: Image.Image, fonts: FontBank, job: PlateJob) -> None:
    """Draw sleek neon cyber-HUD outer perimeter rails (>= 54px from edge so
    outer 48px stays 100% pure #1a1b26) with neon blue/cyan/violet brackets,
    top/bottom metadata, and subtle vertical side-rail marks strictly in the
    left/right margins.
    """
    draw = ImageDraw.Draw(canvas)
    m_out = 54
    rail = 18
    x0, y0, x1, y1 = m_out, m_out, WIDTH - m_out, HEIGHT - m_out
    ix0, iy0, ix1, iy1 = x0 + rail, y0 + rail, x1 - rail, y1 - rail

    # Dark Midnight Alley perimeter rails
    draw.rectangle([x0, y0, x1, iy0], fill=(*MIDNIGHT_ALLEY, 240))
    draw.rectangle([x0, iy1, x1, y1], fill=(*MIDNIGHT_ALLEY, 240))
    draw.rectangle([x0, iy0, ix0, iy1], fill=(*MIDNIGHT_ALLEY, 240))
    draw.rectangle([ix1, iy0, x1, iy1], fill=(*MIDNIGHT_ALLEY, 240))

    # Subtle structural neon bay ticks along rails
    for y_cur in range(iy0 + 48, iy1 - 48, 120):
        draw.line([(x0 + 4, y_cur), (ix0 - 4, y_cur)], fill=(*RAISED_SURFACE, 210), width=2)
        draw.line([(ix1 + 4, y_cur), (x1 - 4, y_cur)], fill=(*RAISED_SURFACE, 210), width=2)
    for x_cur in range(ix0 + 64, ix1 - 64, 160):
        draw.line([(x_cur, y0 + 4), (x_cur, iy0 - 4)], fill=(*RAISED_SURFACE, 190), width=2)
        draw.line([(x_cur, iy1 + 4), (x_cur, y1 - 4)], fill=(*RAISED_SURFACE, 190), width=2)

    draw.rectangle([x0, y0, x1, y1], outline=(*RAISED_SURFACE, 235), width=2)
    draw.rectangle([ix0, iy0, ix1, iy1], outline=(*SELECTION_SLATE, 235), width=1)

    # Neon Cyan (top) & Cyber Violet (bottom) corner brackets
    cl = 52
    draw.line([(x0, y0 + cl), (x0, y0), (x0 + cl, y0)], fill=(*ELECTRIC_CYAN, 235), width=3)
    draw.line([(x1 - cl, y0), (x1, y0), (x1, y0 + cl)], fill=(*ELECTRIC_CYAN, 235), width=3)
    draw.line([(x0, y1 - cl), (x0, y1), (x0 + cl, y1)], fill=(*CYBER_VIOLET, 235), width=3)
    draw.line([(x1 - cl, y1), (x1, y1), (x1, y1 - cl)], fill=(*CYBER_VIOLET, 235), width=3)

    # Corner registration pips (Blue / Cyan / Violet / Sakura Red)
    for gx0, gy0, col in [
        (x0, y0, ELECTRIC_CYAN),
        (ix1, y0, NEON_BLUE),
        (x0, iy1, CYBER_VIOLET),
        (ix1, iy1, SAKURA_RED),
    ]:
        draw.rectangle([gx0, gy0, gx0 + rail, gy0 + rail], fill=(*SELECTION_SLATE, 255), outline=(*RAISED_SURFACE, 255), width=1)
        cx, cy = gx0 + rail // 2, gy0 + rail // 2
        draw.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=(*col, 250))

    # Top-left & top-right micro HUD metadata + bottom-right colophon
    f_micro = fonts.get("mono_med", 18)
    f_colophon = fonts.get("mono_med", 19)
    draw_tracked_text(
        draw,
        (ix0 + 26, iy0 + 18),
        f"TOKYO NIGHT REBORN // ANIME EDITION // PLATE {job.plate_num:02d}",
        f_micro,
        (*LAVENDER_FOG, 215),
        tracking=2.3,
        align="left",
    )
    draw_tracked_text(
        draw,
        (ix1 - 26, iy0 + 18),
        COORDS_TEXT,
        f_micro,
        (*ELECTRIC_CYAN, 200),
        tracking=2.1,
        align="right",
    )
    draw_tracked_text(
        draw,
        (ix1 - 26, iy1 - 38),
        BUILT_BY_TEXT,
        f_colophon,
        (*LAVENDER_FOG, 210),
        tracking=2.6,
        align="right",
    )

    # Minimalist vertical side-margin labels on left & right rails (rotated 90/-90 deg,
    # strictly in the narrow gap between outer rail and inner art/column area)
    f_vert = fonts.get("mono_bold", 14)

    def paste_vertical_label(text: str, color: tuple[int, int, int], x_center: int, rotate_deg: int) -> None:
        tw = int(measure_tracked(f_vert, text, 2.8)) + 16
        th = 28
        strip = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(strip)
        draw_tracked_text(sdraw, (8, 4), text, f_vert, (*color, 185), tracking=2.8, align="left")
        rot = strip.rotate(rotate_deg, expand=True)
        canvas.alpha_composite(rot, (x_center - rot.width // 2, (HEIGHT - rot.height) // 2))

    paste_vertical_label(f"TOKYO NIGHT // REBORN  •  PLATE {job.plate_num:02d}", NEON_BLUE, ix0 + 20, 90)
    paste_vertical_label("ANIME EDITION  •  #1A1B26  •  35.68°N", CYBER_VIOLET, ix1 - 20, -90)


# ---------------------------------------------------------------------------
# 4. Artwork Preparation & Unobstructed Neon-Framed Aperture
# ---------------------------------------------------------------------------

def prepare_artwork(src_path: Path, max_w: int, max_h: int) -> tuple[Image.Image, float, float]:
    """Scale artwork strictly preserving native aspect ratio (zero cropping/stretching)."""
    with Image.open(src_path) as raw:
        rgb = raw.convert("RGB")
        src_w, src_h = rgb.size

    native_ar = src_w / src_h
    scale = min(max_w / src_w, max_h / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))
    resized = rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)
    return resized, native_ar, new_w / new_h


def paste_framed_artwork(canvas: Image.Image, art: Image.Image, cx: int, cy: int) -> tuple[int, int, int, int]:
    aw, ah = art.size
    ax = int(round(cx - aw / 2))
    ay = int(round(cy - ah / 2))

    mat_pad = 12
    fx0, fy0 = ax - mat_pad - 10, ay - mat_pad - 10
    fx1, fy1 = ax + aw + mat_pad + 10, ay + ah + mat_pad + 10

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rectangle([fx0 - 4, fy0 - 4, fx1 + 4, fy1 + 4], outline=(*NEON_BLUE, 55), width=8)
    sdraw.rectangle([fx0 + 8, fy0 + 12, fx1 + 12, fy1 + 16], fill=(8, 9, 15, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=18))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([fx0, fy0, fx1, fy1], fill=(*MIDNIGHT_ALLEY, 255))
    draw.rectangle([ax - 3, ay - 3, ax + aw + 2, ay + ah + 2], fill=(*TOKYO_INDIGO, 255))
    canvas.paste(art.convert("RGBA"), (ax, ay))

    draw.rectangle([fx0, fy0, fx1, fy1], outline=(*RAISED_SURFACE, 245), width=2)
    draw.rectangle([fx0 + 7, fy0 + 7, fx1 - 7, fy1 - 7], outline=(*SELECTION_SLATE, 240), width=1)

    gap = 12
    bl = 38
    bx0, by0, bx1, by1 = fx0 - gap, fy0 - gap, fx1 + gap, fy1 + gap
    draw.line([(bx0, by0 + bl), (bx0, by0), (bx0 + bl, by0)], fill=(*ELECTRIC_CYAN, 235), width=2)
    draw.line([(bx1 - bl, by0), (bx1, by0), (bx1, by0 + bl)], fill=(*ELECTRIC_CYAN, 235), width=2)
    draw.line([(bx0, by1 - bl), (bx0, by1), (bx0 + bl, by1)], fill=(*CYBER_VIOLET, 235), width=2)
    draw.line([(bx1 - bl, by1), (bx1, by1), (bx1, by1 - bl)], fill=(*CYBER_VIOLET, 235), width=2)

    pip = 5
    draw.rectangle([bx0, by0, bx0 + pip, by0 + pip], fill=(*ELECTRIC_CYAN, 250))
    draw.rectangle([bx1 - pip, by0, bx1, by0 + pip], fill=(*NEON_BLUE, 250))
    draw.rectangle([bx0, by1 - pip, bx0 + pip, by1], fill=(*CYBER_VIOLET, 250))
    draw.rectangle([bx1 - pip, by1 - pip, bx1, by1], fill=(*SAKURA_RED, 250))

    return (fx0, fy0, fx1, fy1)


# ---------------------------------------------------------------------------
# 5. Plate Renderers (Alternating Offset Left/Right & Centered Showcase)
# ---------------------------------------------------------------------------

def render_plate(
    job: PlateJob,
    fonts: FontBank,
    crest_lg: Image.Image,
    divider_strip: Image.Image,
) -> tuple[Image.Image, float, float]:
    canvas = make_tokyo_canvas(seed=82000 + job.plate_num, layout=job.layout)
    draw_cyber_outer_rails(canvas, fonts, job)
    draw = ImageDraw.Draw(canvas)

    if job.layout in ("offset_left", "offset_right"):
        # Generous 16:9 aperture cleanly inside the side rails (leaves room for vertical rail text)
        max_w, max_h = 1480, 1280
        art, native_ar, rendered_ar = prepare_artwork(job.src_path, max_w, max_h)

        if job.layout == "offset_left":
            art_cx = 940
            col_cx = 2235
        else:
            art_cx = WIDTH - 940
            col_cx = WIDTH - 2235

        art_cy = HEIGHT // 2 + 8
        paste_framed_artwork(canvas, art, art_cx, art_cy)

        # Editorial Typography & Tokyo Neon Crest Column
        cw, ch = crest_lg.size
        crest_y = 290
        canvas.alpha_composite(crest_lg, (int(col_cx - cw // 2), crest_y))

        f_jp = fonts.get("jp_bold", 26)
        f_title = fonts.get("display_bold", 82)
        f_sub = fonts.get("sub_sans", 23)
        f_stage = fonts.get("mono_bold", 20)

        jp_y = crest_y + ch + 34
        draw_tracked_text(draw, (col_cx, jp_y), JP_SUBTITLE, f_jp, (*ELECTRIC_CYAN, 235), tracking=6.0, align="center")

        t_y = jp_y + 44
        draw_tracked_text(draw, (col_cx, t_y), TITLE_MAIN, f_title, (*MOONLIT_MIST, 255), tracking=10.0, align="center")

        sub_y = t_y + 104
        draw_tracked_text(draw, (col_cx, sub_y), SUBTITLE_TEXT, f_sub, (*CYBER_VIOLET, 245), tracking=5.0, align="center")

        sw, sh = divider_strip.size
        strip_y = sub_y + 44
        canvas.alpha_composite(divider_strip, (int(col_cx - sw // 2), strip_y))

        stage_y = strip_y + sh + 26
        draw_tracked_text(
            draw,
            (col_cx, stage_y),
            f"PLATE {job.plate_num:02d} // {job.stage_label}",
            f_stage,
            (*LAVENDER_FOG, 245),
            tracking=2.8,
            align="center",
        )

        tbar = render_svg_image(build_spec_bar_svg(job.sector_code, job.plate_num, 690, 82), 690, 82)
        canvas.alpha_composite(tbar, (int(col_cx - tbar.width // 2), stage_y + 62))

    else:
        # Full-Width Centered Showcase Hero Layout
        max_w, max_h = 1920, 1080
        art, native_ar, rendered_ar = prepare_artwork(job.src_path, max_w, max_h)
        paste_framed_artwork(canvas, art, WIDTH // 2, 705)

        f_title = fonts.get("display_bold", 72)
        f_jp = fonts.get("jp_bold", 22)
        f_stage = fonts.get("mono_bold", 20)

        sw, sh = divider_strip.size
        strip_y = 1320
        canvas.alpha_composite(divider_strip, (WIDTH // 2 - sw // 2, strip_y))

        ty = strip_y + sh + 14
        draw_tracked_text(draw, (WIDTH // 2, ty), TITLE_MAIN, f_title, (*MOONLIT_MIST, 255), tracking=14.0, align="center")

        sub_y = ty + 88
        draw_tracked_text(draw, (WIDTH // 2, sub_y), f"{SUBTITLE_TEXT}  •  {JP_SUBTITLE}", f_jp, (*ELECTRIC_CYAN, 235), tracking=3.5, align="center")

        div_y = sub_y + 44
        draw.line([(WIDTH // 2 - 360, div_y), (WIDTH // 2 - 18, div_y)], fill=(*RAISED_SURFACE, 230), width=2)
        draw.line([(WIDTH // 2 + 18, div_y), (WIDTH // 2 + 360, div_y)], fill=(*RAISED_SURFACE, 230), width=2)
        draw.polygon(
            [(WIDTH // 2, div_y - 7), (WIDTH // 2 + 7, div_y), (WIDTH // 2, div_y + 7), (WIDTH // 2 - 7, div_y)],
            fill=(*SAKURA_RED, 255),
        )

        draw_tracked_text(
            draw,
            (WIDTH // 2, div_y + 20),
            f"PLATE {job.plate_num:02d} // {job.stage_label} • SHOWCASE",
            f_stage,
            (*LAVENDER_FOG, 240),
            tracking=3.4,
            align="center",
        )

        tbar = render_svg_image(build_spec_bar_svg(job.sector_code, job.plate_num, 520, 60), 520, 60)
        canvas.alpha_composite(tbar, (124, HEIGHT - 156))

    return canvas.convert("RGB"), native_ar, rendered_ar


# ---------------------------------------------------------------------------
# 6. README Hero Image (2688x1512 WebP matching Techaeris hero banner spec)
# ---------------------------------------------------------------------------

def render_hero_banner(
    left_art_path: Path,
    right_art_path: Path,
    total_count: int,
    fonts: FontBank,
    out_path: Path,
) -> None:
    bw, bh = 2688, 1512
    canvas = make_tokyo_canvas(seed=82999, layout="showcase", width=bw, height=bh)
    draw = ImageDraw.Draw(canvas)

    m, rail = 32, 18
    x0, y0, x1, y1 = m, m, bw - m, bh - m
    ix0, iy0, ix1, iy1 = x0 + rail, y0 + rail, x1 - rail, y1 - rail
    draw.rectangle([x0, y0, x1, iy0], fill=(*MIDNIGHT_ALLEY, 245))
    draw.rectangle([x0, iy1, x1, y1], fill=(*MIDNIGHT_ALLEY, 245))
    draw.rectangle([x0, iy0, ix0, iy1], fill=(*MIDNIGHT_ALLEY, 245))
    draw.rectangle([ix1, iy0, x1, iy1], fill=(*MIDNIGHT_ALLEY, 245))
    draw.rectangle([x0, y0, x1, y1], outline=(*RAISED_SURFACE, 240), width=2)
    draw.rectangle([ix0, iy0, ix1, iy1], outline=(*SELECTION_SLATE, 225), width=1)

    cl = 52
    draw.line([(x0, y0 + cl), (x0, y0), (x0 + cl, y0)], fill=(*ELECTRIC_CYAN, 240), width=3)
    draw.line([(x1 - cl, y0), (x1, y0), (x1, y0 + cl)], fill=(*ELECTRIC_CYAN, 240), width=3)
    draw.line([(x0, y1 - cl), (x0, y1), (x0 + cl, y1)], fill=(*CYBER_VIOLET, 240), width=3)
    draw.line([(x1 - cl, y1), (x1, y1), (x1, y1 - cl)], fill=(*CYBER_VIOLET, 240), width=3)

    # Top & bottom outer HUD headers
    f_hdr = fonts.get("mono_med", 20)
    draw_tracked_text(draw, (ix0 + 30, iy0 + 22), "TOKYO NIGHT REBORN // ANIME EDITION", f_hdr, (*LAVENDER_FOG, 215), tracking=2.4, align="left")
    draw_tracked_text(draw, (ix1 - 30, iy0 + 22), COORDS_TEXT, f_hdr, (*ELECTRIC_CYAN, 210), tracking=2.2, align="right")
    draw_tracked_text(draw, (ix0 + 30, iy1 - 44), "OMARCHY 4.6+ // TOKYO NIGHT REBORN", f_hdr, (*LAVENDER_FOG, 200), tracking=2.2, align="left")
    draw_tracked_text(draw, (ix1 - 30, iy1 - 44), BUILT_BY_TEXT, f_hdr, (*LAVENDER_FOG, 220), tracking=2.4, align="right")

    # Subtle registration crosshairs matching Chicago & Imperial Trooper hero layout
    for cx_m, cy_m in [(248, 224), (1016, 224), (1672, 224), (2440, 224), (248, 1288), (1016, 1288), (1672, 1288), (2440, 1288)]:
        draw.line([(cx_m - 12, cy_m), (cx_m + 12, cy_m)], fill=(*RAISED_SURFACE, 210), width=1)
        draw.line([(cx_m, cy_m - 12), (cx_m, cy_m + 12)], fill=(*RAISED_SURFACE, 210), width=1)

    def fit_panel(p: Path, pw: int, ph: int) -> Image.Image:
        with Image.open(p) as raw:
            im = raw.convert("RGB")
            iw, ih = im.size
            scale = max(pw / iw, ph / ih)
            nw, nh = int(round(iw * scale)), int(round(ih * scale))
            im = im.resize((nw, nh), Image.Resampling.LANCZOS)
            lx = (nw - pw) // 2
            ly = (nh - ph) // 2
            return im.crop((lx, ly, lx + pw, ly + ph))

    pw, ph = 660, 960
    py = (bh - ph) // 2 + 12
    f_cap = fonts.get("mono_med", 18)
    for px, pth, accent, cap in [
        (168, left_art_path, ELECTRIC_CYAN, "PLATE 07 // KABUKICHO ICHIBANGAI ARCH"),
        (bw - 168 - pw, right_art_path, CYBER_VIOLET, "PLATE 01 // SHIBUYA CENTER-GAI"),
    ]:
        panel = fit_panel(pth, pw, ph)
        draw_tracked_text(draw, (px + pw // 2, py - 44), cap, f_cap, (*LAVENDER_FOG, 215), tracking=2.2, align="center")
        draw.rectangle([px - 14, py - 14, px + pw + 14, py + ph + 14], fill=(*MIDNIGHT_ALLEY, 255), outline=(*RAISED_SURFACE, 245), width=2)
        draw.rectangle([px - 3, py - 3, px + pw + 2, py + ph + 2], fill=(*TOKYO_INDIGO, 255))
        canvas.paste(panel.convert("RGBA"), (px, py))
        bl = 36
        draw.line([(px - 24, py - 24 + bl), (px - 24, py - 24), (px - 24 + bl, py - 24)], fill=(*accent, 235), width=2)
        draw.line([(px + pw + 24 - bl, py - 24), (px + pw + 24, py - 24), (px + pw + 24, py - 24 + bl)], fill=(*accent, 235), width=2)
        draw.line([(px - 24, py + ph + 24 - bl), (px - 24, py + ph + 24), (px - 24 + bl, py + ph + 24)], fill=(*accent, 235), width=2)
        draw.line([(px + pw + 24 - bl, py + ph + 24), (px + pw + 24, py + ph + 24), (px + pw + 24, py + ph + 24 - bl)], fill=(*accent, 235), width=2)

    ccx = bw // 2
    crest = render_svg_image(build_tokyo_crest_svg(330), 330, 330)
    canvas.alpha_composite(crest, (ccx - 165, 210))

    draw_tracked_text(draw, (ccx, 586), JP_SUBTITLE, fonts.get("jp_bold", 30), (*ELECTRIC_CYAN, 240), tracking=6.5, align="center")
    draw_tracked_text(draw, (ccx, 650), TITLE_MAIN, fonts.get("display_bold", 88), (*MOONLIT_MIST, 255), tracking=12.0, align="center")
    draw_tracked_text(draw, (ccx, 766), SUBTITLE_TEXT, fonts.get("sub_sans", 27), (*CYBER_VIOLET, 245), tracking=5.8, align="center")

    strip = render_svg_image(build_neon_divider_svg(440, 44), 440, 44)
    canvas.alpha_composite(strip, (ccx - 220, 836))

    draw_tracked_text(
        draw,
        (ccx, 918),
        "OMARCHY 4.6+ THEME  //  STOCK TOKYO NIGHT ENGINE",
        fonts.get("mono_bold", 21),
        (*LAVENDER_FOG, 240),
        tracking=2.4,
        align="center",
    )

    tbar = render_svg_image(build_spec_bar_svg("TNR // 4.6+", total_count, 720, 86), 720, 86)
    canvas.alpha_composite(tbar, (ccx - 360, 994))

    save_clean_webp(canvas.convert("RGB"), out_path, quality=86)


def save_clean_webp(img: Image.Image, out_path: Path, quality: int = WEBP_QUALITY) -> None:
    """Save crisp WebP with stripped EXIF/ICC metadata."""
    img.save(out_path, format="WEBP", quality=quality, method=6)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate framed Tokyo Night Reborn — Anime Edition wallpapers.")
    parser.add_argument("--source-dir", type=Path, required=True, help="Directory of source anime wallpapers")
    parser.add_argument("--output-dir", type=Path, required=True, help="Output directory for 2880x1800 WebP wallpapers")
    parser.add_argument("--assets-dir", type=Path, default=None, help="Optional assets directory for README previews & hero banner")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker count")
    args = parser.parse_args()

    sources = sorted(
        (p for p in args.source_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS),
        key=natural_key,
    )
    if not sources:
        raise SystemExit(f"No source images found in {args.source_dir}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.assets_dir:
        args.assets_dir.mkdir(parents=True, exist_ok=True)

    jobs: list[PlateJob] = []
    # 1..N Alternating Offset Left / Right Editorial Plates
    for idx, src_path in enumerate(sources, start=1):
        label, sector = SCENE_META[idx - 1] if idx <= len(SCENE_META) else (f"TOKYO NIGHT // SCENE {idx:02d}", f"TNR-{idx:02d} // ANIME")
        layout = "offset_left" if (idx % 2 == 1) else "offset_right"
        jobs.append(PlateJob(idx, src_path, layout, label, sector))

    # Centered Showcase Hero Variants for top featured anime scenes
    next_num = len(sources) + 1
    for src_idx in SHOWCASE_SOURCE_INDICES:
        if 1 <= src_idx <= len(sources):
            label, _ = SCENE_META[src_idx - 1] if src_idx <= len(SCENE_META) else (f"TOKYO NIGHT // SCENE {src_idx:02d}", "HERO // SHOWCASE")
            jobs.append(PlateJob(next_num, sources[src_idx - 1], "showcase", label, "HERO // SHOWCASE"))
            next_num += 1

    fonts = FontBank()
    crest_lg = render_svg_image(build_tokyo_crest_svg(330), 330, 330)
    divider_strip = render_svg_image(build_neon_divider_svg(360, 38), 360, 38)

    preview_plates = {1, 7, 10, 21}

    def process_one(job: PlateJob) -> str:
        out_name = f"tokyo-anime-{job.plate_num:02d}.webp"
        out_path = args.output_dir / out_name
        img, native_ar, rendered_ar = render_plate(job, fonts, crest_lg, divider_strip)
        save_clean_webp(img, out_path, WEBP_QUALITY)

        if args.assets_dir and job.plate_num in preview_plates:
            thumb = img.resize((1200, 750), Image.Resampling.LANCZOS)
            save_clean_webp(thumb, args.assets_dir / f"preview-anime-{job.plate_num:02d}.webp", 80)

        ar_delta = abs(native_ar - rendered_ar)
        return f"OK {out_name} [{job.layout}] ({out_path.stat().st_size // 1024} KB, ar_delta={ar_delta:.5f})"

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for msg in pool.map(process_one, jobs):
            print(msg, flush=True)

    if args.assets_dir and len(sources) >= 2:
        left_src = sources[6] if len(sources) >= 7 else sources[1]
        right_src = sources[0]
        render_hero_banner(
            left_src,
            right_src,
            len(jobs),
            fonts,
            args.assets_dir / "hero.webp",
        )
        print(f"OK hero.webp -> {args.assets_dir / 'hero.webp'}", flush=True)

    print(f"Generated {len(jobs)} framed anime wallpapers in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
