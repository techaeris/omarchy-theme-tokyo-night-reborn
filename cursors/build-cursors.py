#!/usr/bin/env python3
"""Build the Tokyo-Neon XCursor (24/32/48px), native SVG Hyprcursor (.hlc) pack,
and Tokyo Night Reborn contact sheet preview (`assets/cursor-preview.png`).

Designed specifically for "Tokyo Night Reborn — Anime Edition" (`tokyo-night-reborn`):
  - Sharp dark-indigo (#1a1b26 / #292e42) cyberpunk/anime pointer with crisp
    Moonlit Mist (#c0caf5) high-contrast outer contour
  - Neon Blue (#7aa2f7), Electric Cyan (#7dcfff), and Cyber Violet (#bb9af7)
    beveled blade accents and geometric energy core
  - 8-frame rotating neon cyber-ring wait spinner (`wait` & `progress`)

Requirements:
  - rsvg-convert (librsvg)
  - Pillow (`uv run --with pillow python3 cursors/build-cursors.py`)
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THEME_NAME = "Tokyo-Neon"
THEME_COMMENT = "Tokyo Night Reborn — Anime Edition — Dark-indigo & neon blue/cyan/violet cyberpunk cursor theme for Omarchy"

TOKYO_INDIGO = "#1a1b26"
MIDNIGHT_ALLEY = "#16161e"
SELECTION_SLATE = "#292e42"
RAISED_SURFACE = "#414868"
LAVENDER_FOG = "#a9b1d6"
MOONLIT_MIST = "#c0caf5"
MUTED_INDIGO = "#565f89"
NEON_BLUE = "#7aa2f7"
ELECTRIC_CYAN = "#7dcfff"
DEEP_CYAN = "#449dab"
CYBER_VIOLET = "#bb9af7"
SOFT_MAGENTA = "#ad8ee6"
SAKURA_RED = "#f7768e"
JADE_GREEN = "#9ece6a"
AMBER_GOLD = "#e0af68"

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 80

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "move", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def diamond_pts(cx: float, cy: float, rx: float, ry: float) -> str:
    return f"{cx:.2f},{cy - ry:.2f} {cx + rx:.2f},{cy:.2f} {cx:.2f},{cy + ry:.2f} {cx - rx:.2f},{cy:.2f}"


def svg_wrap(body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">\n'
        '      <feDropShadow dx="0" dy="0.9" stdDeviation="0.8" flood-color="#0b0c14" flood-opacity="0.65"/>\n'
        "    </filter>\n"
        '    <linearGradient id="indigoBody" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{SELECTION_SLATE}"/>\n'
        f'      <stop offset="55%" stop-color="{TOKYO_INDIGO}"/>\n'
        f'      <stop offset="100%" stop-color="{MIDNIGHT_ALLEY}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="cyberArc" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{ELECTRIC_CYAN}"/>\n'
        f'      <stop offset="50%" stop-color="{NEON_BLUE}"/>\n'
        f'      <stop offset="100%" stop-color="{CYBER_VIOLET}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="cyanBlade" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{ELECTRIC_CYAN}"/>\n'
        f'      <stop offset="100%" stop-color="{NEON_BLUE}"/>\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f'  <g filter="url(#shadow)">\n{body}\n  </g>\n'
        "</svg>\n"
    )


def tokyo_cyber_pointer(scale: float = 1.0) -> str:
    """Sharp dark-indigo (#1a1b26) cyberpunk/anime blade pointer with Moonlit Mist
    contour, Electric Cyan (#7dcfff) & Neon Blue (#7aa2f7) faceted edge bevels,
    and a Cyber Violet (#bb9af7) geometric energy core.
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    pts = "3.0,2.5 5.4,25.6 10.8,19.4 15.2,28.8 18.4,27.2 14.0,18.0 23.0,16.4"
    core = diamond_pts(10.0, 12.8, 2.5, 3.2)
    return (
        f'    <g{tf}>\n'
        # Crisp Moonlit Mist outer contour for instant legibility on dark surfaces
        f'      <polygon points="{pts}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.35" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Dark Tokyo Indigo body
        f'      <polygon points="{pts}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Electric Cyan -> Neon Blue sharp inner anime-blade facet
        f'      <polyline points="5.6,23.2 4.2,5.3 20.1,15.6" fill="none" stroke="url(#cyanBlade)" stroke-width="1.35" stroke-linejoin="miter"/>\n'
        # Electric Cyan apex tip + Cyber Violet faceted energy core + Neon Blue tail pip
        f'      <polygon points="3.0,2.5 6.0,4.7 4.3,6.1" fill="{ELECTRIC_CYAN}"/>\n'
        f'      <polygon points="{core}" fill="{CYBER_VIOLET}" stroke="{ELECTRIC_CYAN}" stroke-width="0.45"/>\n'
        f'      <polygon points="15.0,25.2 16.9,24.4 17.5,26.3 15.6,27.1" fill="{NEON_BLUE}"/>\n'
        "    </g>"
    )


def neon_cyber_ring_spinner_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating neon cyber-ring wait spinner."""
    angle = frame_idx * 45.0
    counter_angle = -frame_idx * 45.0
    r_outer = r * 0.84
    r_inner = r * 0.56

    # Primary glowing Electric Cyan -> Neon Blue -> Cyber Violet sweep arc (145 deg)
    a0 = math.radians(-75.0)
    a1 = math.radians(70.0)
    ax0, ay0 = cx + r_outer * math.cos(a0), cy + r_outer * math.sin(a0)
    ax1, ay1 = cx + r_outer * math.cos(a1), cy + r_outer * math.sin(a1)

    # Opposite secondary Cyber Violet counter-arc (70 deg)
    b0 = math.radians(125.0)
    b1 = math.radians(195.0)
    bx0, by0 = cx + r_outer * math.cos(b0), cy + r_outer * math.sin(b0)
    bx1, by1 = cx + r_outer * math.cos(b1), cy + r_outer * math.sin(b1)

    tick_in = r * 0.68
    tick_out = r * 0.96
    core_d = diamond_pts(cx, cy, r * 0.34, r * 0.34)

    return (
        # High-contrast Moonlit Mist outer halo + dark indigo cyber housing
        f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 1.3:.1f}" fill="{MOONLIT_MIST}"/>\n'
        f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 0.2:.1f}" fill="{MIDNIGHT_ALLEY}" stroke="{RAISED_SURFACE}" stroke-width="0.9"/>\n'
        f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer:.2f}" fill="{TOKYO_INDIGO}" stroke="{SELECTION_SLATE}" stroke-width="1.2"/>\n'
        # Cardinal HUD ticks
        f'    <line x1="{cx:.2f}" y1="{cy - tick_out:.2f}" x2="{cx:.2f}" y2="{cy - tick_in:.2f}" stroke="{NEON_BLUE}" stroke-width="1.0"/>\n'
        f'    <line x1="{cx:.2f}" y1="{cy + tick_in:.2f}" x2="{cx:.2f}" y2="{cy + tick_out:.2f}" stroke="{NEON_BLUE}" stroke-width="1.0"/>\n'
        f'    <line x1="{cx - tick_out:.2f}" y1="{cy:.2f}" x2="{cx - tick_in:.2f}" y2="{cy:.2f}" stroke="{CYBER_VIOLET}" stroke-width="1.0"/>\n'
        f'    <line x1="{cx + tick_in:.2f}" y1="{cy:.2f}" x2="{cx + tick_out:.2f}" y2="{cy:.2f}" stroke="{CYBER_VIOLET}" stroke-width="1.0"/>\n'
        # Counter-rotating inner neon cyber ring + diamond core
        f'    <g transform="rotate({counter_angle:.1f} {cx:.1f} {cy:.1f})">\n'
        f'      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_inner:.2f}" fill="none" stroke="{NEON_BLUE}" stroke-width="0.9" stroke-dasharray="3.2 2.4"/>\n'
        f'      <polygon points="{core_d}" fill="{CYBER_VIOLET}" stroke="{ELECTRIC_CYAN}" stroke-width="0.55"/>\n'
        f'      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(1.0, r * 0.13):.2f}" fill="{TOKYO_INDIGO}"/>\n'
        "    </g>\n"
        # Rotating primary neon cyber-ring arc + leading cyan pulse node
        f'    <g transform="rotate({angle:.1f} {cx:.1f} {cy:.1f})">\n'
        f'      <path d="M {ax0:.2f} {ay0:.2f} A {r_outer:.2f} {r_outer:.2f} 0 0 1 {ax1:.2f} {ay1:.2f}" fill="none" stroke="url(#cyberArc)" stroke-width="{max(1.4, r * 0.22):.2f}" stroke-linecap="round"/>\n'
        f'      <path d="M {bx0:.2f} {by0:.2f} A {r_outer:.2f} {r_outer:.2f} 0 0 1 {bx1:.2f} {by1:.2f}" fill="none" stroke="{CYBER_VIOLET}" stroke-width="{max(1.1, r * 0.15):.2f}" stroke-linecap="round"/>\n'
        f'      <circle cx="{ax1:.2f}" cy="{ay1:.2f}" r="{max(1.2, r * 0.17):.2f}" fill="{MOONLIT_MIST}" stroke="{ELECTRIC_CYAN}" stroke-width="0.65"/>\n'
        "    </g>"
    )


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    # 1. default (sharp dark-indigo cyberpunk/anime pointer)
    svgs["default"] = [svg_wrap(tokyo_cyber_pointer())]

    # 2. pointer (cyberpunk angular gloved hand with cyan/blue/violet accent lines)
    hand_d = "M 11 3 L 13.4 4.2 L 13.4 12.2 L 16.0 11.2 L 18.2 12.6 L 20.6 12.2 L 22.8 14.0 L 25.0 14.2 L 26.2 16.4 L 25.4 23.0 L 21.8 27.6 L 13.8 27.6 L 9.2 24.4 L 5.2 17.8 L 6.6 15.0 L 9.2 16.2 L 9.2 4.2 Z"
    svgs["pointer"] = [svg_wrap(
        f'    <path d="{hand_d}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.35" stroke-linejoin="miter"/>\n'
        f'    <path d="{hand_d}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
        f'    <line x1="14.5" y1="16" x2="14.5" y2="23.2" stroke="{ELECTRIC_CYAN}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'    <line x1="18.2" y1="16.5" x2="18.2" y2="23.2" stroke="{NEON_BLUE}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'    <line x1="21.8" y1="17.5" x2="21.8" y2="22.8" stroke="{CYBER_VIOLET}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'    <rect x="10.3" y="4.5" width="2.1" height="2.1" fill="{ELECTRIC_CYAN}"/>'
    )]

    # 3. text (Neon Cyber I-beam)
    svgs["text"] = [svg_wrap(
        f'    <path d="M 11 5 L 21 5 M 11 27 L 21 27 M 16 5 L 16 27" stroke="{MIDNIGHT_ALLEY}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'    <path d="M 11.4 5 L 20.6 5 M 11.4 27 L 20.6 27 M 16 5 L 16 27" stroke="{MOONLIT_MIST}" stroke-width="2.0" stroke-linecap="square"/>\n'
        f'    <line x1="13.2" y1="16" x2="18.8" y2="16" stroke="{ELECTRIC_CYAN}" stroke-width="1.9" stroke-linecap="square"/>'
    )]

    # 4. vertical-text
    svgs["vertical-text"] = [svg_wrap(
        f'    <path d="M 5 11 L 5 21 M 27 11 L 27 21 M 5 16 L 27 16" stroke="{MIDNIGHT_ALLEY}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'    <path d="M 5 11.4 L 5 20.6 M 27 11.4 L 27 20.6 M 5 16 L 27 16" stroke="{MOONLIT_MIST}" stroke-width="2.0" stroke-linecap="square"/>\n'
        f'    <line x1="16" y1="13.2" x2="16" y2="18.8" stroke="{ELECTRIC_CYAN}" stroke-width="1.9" stroke-linecap="square"/>'
    )]

    # 5. crosshair (Neon Cyber Targeting Reticle)
    c_dia = diamond_pts(16.0, 16.0, 3.8, 3.8)
    svgs["crosshair"] = [svg_wrap(
        f'    <path d="M 7.5 11.8 L 7.5 7.5 L 11.8 7.5 M 20.2 7.5 L 24.5 7.5 L 24.5 11.8 M 7.5 20.2 L 7.5 24.5 L 11.8 24.5 M 20.2 24.5 L 24.5 24.5 L 24.5 20.2" fill="none" stroke="{MIDNIGHT_ALLEY}" stroke-width="3.6" stroke-linecap="square"/>\n'
        f'    <path d="M 16 2.5 L 16 10.4 M 16 21.6 L 16 29.5 M 2.5 16 L 10.4 16 M 21.6 16 L 29.5 16" stroke="{MIDNIGHT_ALLEY}" stroke-width="3.8" stroke-linecap="square"/>\n'
        f'    <path d="M 7.5 11.8 L 7.5 7.5 L 11.8 7.5 M 20.2 7.5 L 24.5 7.5 L 24.5 11.8" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="1.6" stroke-linecap="square"/>\n'
        f'    <path d="M 7.5 20.2 L 7.5 24.5 L 11.8 24.5 M 20.2 24.5 L 24.5 24.5 L 24.5 20.2" fill="none" stroke="{CYBER_VIOLET}" stroke-width="1.6" stroke-linecap="square"/>\n'
        f'    <path d="M 16 3 L 16 10.8 M 16 21.2 L 16 29 M 3 16 L 10.8 16 M 21.2 16 L 29 16" stroke="{MOONLIT_MIST}" stroke-width="1.7" stroke-linecap="square"/>\n'
        f'    <polygon points="{c_dia}" fill="{NEON_BLUE}" stroke="{ELECTRIC_CYAN}" stroke-width="0.6"/>'
    )]

    # 6. cell
    cell_d = "M 13 5 L 19 5 L 19 13 L 27 13 L 27 19 L 19 19 L 19 27 L 13 27 L 13 19 L 5 19 L 5 13 L 13 13 Z"
    svgs["cell"] = [svg_wrap(
        f'    <path d="{cell_d}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.3" stroke-linejoin="miter"/>\n'
        f'    <path d="{cell_d}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
        f'    <polygon points="{diamond_pts(16.0, 16.0, 2.7, 2.7)}" fill="{ELECTRIC_CYAN}"/>'
    )]

    # 7. grab
    grab_d = "M 11.5 13 L 11.5 7.2 L 13.5 7.2 L 13.5 12.2 L 15 12.2 L 15 5.8 L 17 5.8 L 17 12.2 L 18.5 12.2 L 18.5 6.8 L 20.5 6.8 L 20.5 12.8 L 22 12.8 L 22 9.0 L 24 9.0 L 24 19.8 L 20.6 26.5 L 12.6 26.5 L 8.2 22.8 L 5.6 16.6 L 7.4 14.6 L 9.8 16.4 L 9.8 12.6 Z"
    svgs["grab"] = [svg_wrap(
        f'    <path d="{grab_d}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.3" stroke-linejoin="miter"/>\n'
        f'    <path d="{grab_d}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
        f'    <line x1="13" y1="22.5" x2="19.5" y2="22.5" stroke="{CYBER_VIOLET}" stroke-width="1.6" stroke-linecap="square"/>'
    )]

    # 8. grabbing
    grabbing_d = "M 9.0 13.6 L 12.4 12.4 L 16.0 11.8 L 19.6 12.4 L 23.0 13.8 L 23.2 21.0 L 19.6 26.5 L 12.8 26.5 L 8.4 22.6 L 7.4 16.4 Z"
    svgs["grabbing"] = [svg_wrap(
        f'    <path d="{grabbing_d}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.3" stroke-linejoin="miter"/>\n'
        f'    <path d="{grabbing_d}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
        f'    <line x1="12.6" y1="15.0" x2="12.6" y2="20.0" stroke="{ELECTRIC_CYAN}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'    <line x1="16.2" y1="14.6" x2="16.2" y2="20.0" stroke="{NEON_BLUE}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'    <line x1="19.7" y1="15.0" x2="19.7" y2="20.0" stroke="{CYBER_VIOLET}" stroke-width="1.2" stroke-linecap="square"/>'
    )]

    # 9. all-resize (4-way neon cyber compass)
    all_d = "M 16 2.8 L 20.8 8.8 L 17.8 8.8 L 17.8 14.2 L 23.2 14.2 L 23.2 11.2 L 29.2 16 L 23.2 20.8 L 23.2 17.8 L 17.8 17.8 L 17.8 23.2 L 20.8 23.2 L 16 29.2 L 11.2 23.2 L 14.2 23.2 L 14.2 17.8 L 8.8 17.8 L 8.8 20.8 L 2.8 16 L 8.8 11.2 L 8.8 14.2 L 14.2 14.2 L 14.2 8.8 L 11.2 8.8 Z"
    svgs["all-resize"] = [svg_wrap(
        f'    <path d="{all_d}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.2" stroke-linejoin="miter"/>\n'
        f'    <path d="{all_d}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
        f'    <polygon points="{diamond_pts(16.0, 16.0, 3.1, 3.1)}" fill="{ELECTRIC_CYAN}" stroke="{CYBER_VIOLET}" stroke-width="0.5"/>'
    )]

    # 10-13. Directional double arrows
    def double_arrow(rot: int) -> str:
        da = "M 3.0 16 L 10.6 10.2 L 9.8 13.8 L 22.2 13.8 L 21.4 10.2 L 29.0 16 L 21.4 21.8 L 22.2 18.2 L 9.8 18.2 L 10.6 21.8 Z"
        return svg_wrap(
            f'    <g transform="rotate({rot} 16 16)">\n'
            f'      <path d="{da}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.3" stroke-linejoin="miter"/>\n'
            f'      <path d="{da}" fill="url(#indigoBody)" stroke="{RAISED_SURFACE}" stroke-width="0.9" stroke-linejoin="miter"/>\n'
            f'      <polygon points="{diamond_pts(16.0, 16.0, 2.3, 2.3)}" fill="{ELECTRIC_CYAN}"/>\n'
            "    </g>"
        )

    svgs["ew-resize"] = [double_arrow(0)]
    svgs["ns-resize"] = [double_arrow(90)]
    svgs["nwse-resize"] = [double_arrow(45)]
    svgs["nesw-resize"] = [double_arrow(-45)]

    # 14. col-resize & 15. row-resize
    def split_resize(rot: int) -> str:
        la = "M 3.2 16 L 10.2 10.6 L 9.6 14 L 13 14 L 13 18 L 9.6 18 L 10.2 21.4 Z"
        ra = "M 28.8 16 L 21.8 10.6 L 22.4 14 L 19 14 L 19 18 L 22.4 18 L 21.8 21.4 Z"
        return svg_wrap(
            f'    <g transform="rotate({rot} 16 16)">\n'
            f'      <rect x="14.2" y="4.0" width="3.6" height="24.0" fill="{NEON_BLUE}" stroke="{MOONLIT_MIST}" stroke-width="1.1"/>\n'
            f'      <path d="{la}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.1" stroke-linejoin="miter"/>\n'
            f'      <path d="{la}" fill="{TOKYO_INDIGO}" stroke="{ELECTRIC_CYAN}" stroke-width="0.8" stroke-linejoin="miter"/>\n'
            f'      <path d="{ra}" fill="none" stroke="{MOONLIT_MIST}" stroke-width="2.1" stroke-linejoin="miter"/>\n'
            f'      <path d="{ra}" fill="{TOKYO_INDIGO}" stroke="{CYBER_VIOLET}" stroke-width="0.8" stroke-linejoin="miter"/>\n'
            "    </g>"
        )

    svgs["col-resize"] = [split_resize(0)]
    svgs["row-resize"] = [split_resize(90)]

    # 16. not-allowed
    svgs["not-allowed"] = [svg_wrap(
        f'    <circle cx="16" cy="16" r="11.0" fill="{MOONLIT_MIST}"/>\n'
        f'    <circle cx="16" cy="16" r="9.8" fill="{TOKYO_INDIGO}" stroke="{SAKURA_RED}" stroke-width="2.6"/>\n'
        f'    <line x1="9.4" y1="9.4" x2="22.6" y2="22.6" stroke="{SAKURA_RED}" stroke-width="2.6" stroke-linecap="square"/>'
    )]

    # 17. help
    svgs["help"] = [svg_wrap(
        tokyo_cyber_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="7.0" fill="{MOONLIT_MIST}"/>\n'
        f'    <circle cx="23.5" cy="23.5" r="6.1" fill="{TOKYO_INDIGO}" stroke="{NEON_BLUE}" stroke-width="1.4"/>\n'
        f'    <path d="M 21.5 21.6 C 21.5 20.1 22.5 19.4 23.6 19.4 C 24.8 19.4 25.5 20.2 25.5 21.2 C 25.5 22.1 24.8 22.6 23.9 23.1 C 23.5 23.4 23.4 23.8 23.4 24.4" fill="none" stroke="{MOONLIT_MIST}" stroke-width="1.6" stroke-linecap="square"/>\n'
        f'    <rect x="22.5" y="25.8" width="2.0" height="2.0" fill="{ELECTRIC_CYAN}"/>'
    )]

    # 18. context-menu
    svgs["context-menu"] = [svg_wrap(
        tokyo_cyber_pointer(0.84) + "\n"
        f'    <rect x="17.0" y="17.4" width="13.0" height="12.4" fill="{MOONLIT_MIST}"/>\n'
        f'    <rect x="17.8" y="18.2" width="11.4" height="10.8" fill="{TOKYO_INDIGO}" stroke="{RAISED_SURFACE}" stroke-width="1.3"/>\n'
        f'    <line x1="20.2" y1="21.2" x2="26.8" y2="21.2" stroke="{ELECTRIC_CYAN}" stroke-width="1.3" stroke-linecap="square"/>\n'
        f'    <line x1="20.2" y1="23.6" x2="26.8" y2="23.6" stroke="{CYBER_VIOLET}" stroke-width="1.3" stroke-linecap="square"/>\n'
        f'    <line x1="20.2" y1="26.0" x2="24.8" y2="26.0" stroke="{NEON_BLUE}" stroke-width="1.3" stroke-linecap="square"/>'
    )]

    # 19. copy
    svgs["copy"] = [svg_wrap(
        tokyo_cyber_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="7.0" fill="{MOONLIT_MIST}"/>\n'
        f'    <circle cx="23.5" cy="23.5" r="6.1" fill="{JADE_GREEN}" stroke="{TOKYO_INDIGO}" stroke-width="1.2"/>\n'
        f'    <path d="M 23.5 20.2 L 23.5 26.8 M 20.2 23.5 L 26.8 23.5" stroke="{TOKYO_INDIGO}" stroke-width="1.9" stroke-linecap="square"/>'
    )]

    # 20. alias
    svgs["alias"] = [svg_wrap(
        tokyo_cyber_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="7.0" fill="{MOONLIT_MIST}"/>\n'
        f'    <circle cx="23.5" cy="23.5" r="6.1" fill="{CYBER_VIOLET}" stroke="{TOKYO_INDIGO}" stroke-width="1.2"/>\n'
        f'    <path d="M 20.6 26.0 C 20.6 22.8 22.4 21.5 25.8 21.5 M 23.8 19.4 L 26.2 21.5 L 23.8 23.6" fill="none" stroke="{TOKYO_INDIGO}" stroke-width="1.6" stroke-linecap="square" stroke-linejoin="miter"/>'
    )]

    # 21. zoom-in & 22. zoom-out
    def zoom_svg(plus: bool) -> str:
        inner = (
            f'    <path d="M 13.5 10.2 L 13.5 16.8 M 10.2 13.5 L 16.8 13.5" stroke="{ELECTRIC_CYAN}" stroke-width="1.8" stroke-linecap="square"/>'
            if plus
            else f'    <path d="M 10.2 13.5 L 16.8 13.5" stroke="{CYBER_VIOLET}" stroke-width="1.8" stroke-linecap="square"/>'
        )
        return svg_wrap(
            f'    <line x1="20.2" y1="20.2" x2="27.2" y2="27.2" stroke="{MOONLIT_MIST}" stroke-width="5.2" stroke-linecap="square"/>\n'
            f'    <line x1="20.2" y1="20.2" x2="27.2" y2="27.2" stroke="{NEON_BLUE}" stroke-width="2.6" stroke-linecap="square"/>\n'
            f'    <circle cx="13.5" cy="13.5" r="9.3" fill="{MOONLIT_MIST}"/>\n'
            f'    <circle cx="13.5" cy="13.5" r="8.1" fill="{TOKYO_INDIGO}" stroke="{CYBER_VIOLET}" stroke-width="1.5"/>\n'
            + inner
        )

    svgs["zoom-in"] = [zoom_svg(True)]
    svgs["zoom-out"] = [zoom_svg(False)]

    # 23. wait (8-frame rotating neon cyber-ring wait spinner)
    svgs["wait"] = [svg_wrap(neon_cyber_ring_spinner_svg(16.0, 16.0, 10.0, i)) for i in range(8)]

    # 24. progress (dark-indigo pointer + 8-frame rotating neon cyber-ring spinner)
    svgs["progress"] = [
        svg_wrap(tokyo_cyber_pointer(0.84) + "\n" + neon_cyber_ring_spinner_svg(23.0, 23.0, 5.7, i))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_content: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_file = tmp_dir / "cursor.svg"
    png_file = tmp_dir / f"cursor_{size}.png"
    svg_file.write_text(svg_content, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_file), "-o", str(png_file)],
        check=True,
    )
    return Image.open(png_file).convert("RGBA")


def write_xcursor(out_path: Path, frames_by_size: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write a standard XCursor binary file (magic Xcur, 32-bit premultiplied ARGB chunks)."""
    ntoc = len(frames_by_size)
    toc_offset = 16
    data_offset = toc_offset + ntoc * 12

    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = data_offset

    for nominal_size, hx, hy, delay, img in frames_by_size:
        w, h = img.size
        raw = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(raw), 4):
            r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
            if a == 0:
                pr = pg = pb = 0
            elif a == 255:
                pr, pg, pb = r, g, b
            else:
                pr = (r * a + 127) // 255
                pg = (g * a + 127) // 255
                pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, nominal_size, cursor_pos)
        chunk_hdr = struct.pack(
            "<IIIIIIIII",
            36,
            0xFFFD0002,
            nominal_size,
            1,
            w,
            h,
            hx,
            hy,
            delay,
        )
        chunks += chunk_hdr + pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_cursor_preview_sheet(svg_map: dict[str, list[str]], out_path: Path, tmp_dir: Path) -> None:
    """Render a crisp Tokyo Night Reborn (#1a1b26 / #16161e) cursor preview contact sheet."""
    W, H = 1600, 820
    bg = (26, 27, 38)          # #1a1b26 Tokyo Indigo
    surf = (22, 22, 30)        # #16161e Midnight Alley
    card_bg = (29, 31, 45)     # subtle indigo swatch well
    sel = (41, 46, 66)         # #292e42 Selection Slate
    raised = (65, 72, 104)     # #414868 Raised Surface
    fg = (169, 177, 214)       # #a9b1d6 Lavender Fog
    bright = (192, 202, 245)   # #c0caf5 Moonlit Mist
    muted = (86, 95, 137)      # #565f89 Muted Indigo
    blue = (122, 162, 247)     # #7aa2f7 Neon Blue
    cyan = (125, 207, 255)     # #7dcfff Electric Cyan
    violet = (187, 154, 247)   # #bb9af7 Cyber Violet

    img = Image.new("RGBA", (W, H), (*bg, 255))
    draw = ImageDraw.Draw(img)

    # Faint neon cyber grid inside outer border
    for x in range(36, W - 36, 32):
        draw.line([(x, 36), (x, H - 36)], fill=(33, 35, 50, 255), width=1)
    for y in range(36, H - 36, 32):
        draw.line([(36, y), (W - 36, y)], fill=(33, 35, 50, 255), width=1)

    # Outer cyber frame + neon cyan/violet corner brackets
    draw.rectangle([16, 16, W - 16, H - 16], outline=(*raised, 240), width=2)
    draw.rectangle([22, 22, W - 22, H - 22], outline=(*sel, 210), width=1)
    for (cx, cy, dx, dy, col) in [
        (16, 16, 1, 1, cyan),
        (W - 16, 16, -1, 1, blue),
        (16, H - 16, 1, -1, violet),
        (W - 16, H - 16, -1, -1, cyan),
    ]:
        draw.line([(cx, cy + dy * 20), (cx, cy), (cx + dx * 20, cy)], fill=(*col, 245), width=3)
        draw.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(*bright, 255))

    f_bold_path = resolve_font("JetBrainsMono Nerd Font:style=Bold")
    f_reg_path = resolve_font("JetBrainsMono Nerd Font:style=Regular")
    f_title = ImageFont.truetype(f_bold_path, 34)
    f_sub = ImageFont.truetype(f_reg_path, 15)
    f_badge = ImageFont.truetype(f_bold_path, 14)
    f_name = ImageFont.truetype(f_bold_path, 14)
    f_desc = ImageFont.truetype(f_reg_path, 12)
    f_sec = ImageFont.truetype(f_bold_path, 15)

    # Header
    draw.text((48, 42), "TOKYO-NEON", font=f_title, fill=(*bright, 255))
    draw.text((48, 84), "CUSTOM CURSOR PACK  //  TOKYO NIGHT REBORN — ANIME EDITION  •  #1A1B26", font=f_sub, fill=(*fg, 255))

    # Right spec badge
    bx0, by0, bx1, by1 = 1044, 46, 1552, 86
    draw.rectangle([bx0, by0, bx1, by1], fill=(*surf, 255), outline=(*raised, 240), width=1)
    draw.rectangle([bx0, by0, bx0 + 5, by1], fill=(*cyan, 255))
    draw.text((bx0 + 18, by0 + 11), "XCURSOR 24/32/48px  •  HYPRCURSOR .HLC  •  94 ALIASES", font=f_badge, fill=(*bright, 255))

    # Header divider with neon diamond
    draw.line([(48, 114), (W // 2 - 14, 114)], fill=(*blue, 220), width=2)
    draw.line([(W // 2 + 14, 114), (W - 48, 114)], fill=(*violet, 220), width=2)
    draw.polygon([(W // 2, 108), (W // 2 + 6, 114), (W // 2, 120), (W // 2 - 6, 114)], fill=(*cyan, 255))

    # 2 rows x 8 columns of key cursors
    grid_items = [
        ("default", "Cyber Blade Ptr"),
        ("pointer", "Neon Hand"),
        ("text", "Cyan I-Beam"),
        ("crosshair", "Cyber Reticle"),
        ("grab", "Open Grab"),
        ("grabbing", "Closed Grab"),
        ("all-resize", "4-Way Neon"),
        ("not-allowed", "Sakura Block"),
        ("ew-resize", "Resize H"),
        ("ns-resize", "Resize V"),
        ("nwse-resize", "Resize NW-SE"),
        ("nesw-resize", "Resize NE-SW"),
        ("col-resize", "Split Col"),
        ("row-resize", "Split Row"),
        ("help", "Help Badge"),
        ("progress", "Ptr + Cyber Ring"),
    ]

    cols = 8
    margin_x = 48
    gap_x = 14
    card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = 178
    row_ys = [136, 330]

    for idx, (cname, cdesc) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + gap_x)
        y0 = row_ys[r]
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rectangle([x0, y0, x1, y1], fill=(*surf, 245), outline=(*raised, 235), width=1)
        draw.line([(x0, y0), (x1, y0)], fill=(*(blue if r == 0 else violet), 220), width=2)
        draw.rectangle([x0, y0, x0 + 6, y0 + 2], fill=(*cyan, 255))

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 12, x1 - 12, y0 + 122
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        icon = render_svg_to_rgba(svg_map[cname][0], 84, tmp_dir)
        ix = (sx0 + sx1) // 2 - icon.width // 2
        iy = (sy0 + sy1) // 2 - icon.height // 2
        img.alpha_composite(icon, (ix, iy))

        tw1 = draw.textlength(cname, font=f_name)
        tw2 = draw.textlength(cdesc, font=f_desc)
        draw.text(((x0 + x1) / 2 - tw1 / 2, y0 + 132), cname, font=f_name, fill=(*bright, 255))
        draw.text(((x0 + x1) / 2 - tw2 / 2, y0 + 153), cdesc, font=f_desc, fill=(*fg, 255))

    # Bottom 8-frame rotating neon cyber-ring wait spinner showcase
    draw.text((48, 532), "WAIT SPINNER  //  8-FRAME ROTATING NEON CYBER-RING (80ms / FRAME)", font=f_sec, fill=(*cyan, 255))

    box_x0, box_y0, box_x1, box_y1 = 48, 562, W - 48, 760
    draw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(*surf, 245), outline=(*raised, 240), width=2)
    draw.rectangle([box_x0 + 4, box_y0 + 4, box_x1 - 4, box_y1 - 4], outline=(*sel, 200), width=1)

    f_pad_x = 18
    f_gap = 14
    fw = (box_x1 - box_x0 - 2 * f_pad_x - 7 * f_gap) // 8
    for i in range(8):
        fx0 = box_x0 + f_pad_x + i * (fw + f_gap)
        fy0 = box_y0 + 16
        fx1 = fx0 + fw
        fy1 = fy0 + 116
        draw.rectangle([fx0, fy0, fx1, fy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        frame_img = render_svg_to_rgba(svg_map["wait"][i], 84, tmp_dir)
        img.alpha_composite(frame_img, ((fx0 + fx1) // 2 - 42, (fy0 + fy1) // 2 - 42))

        lbl = f"FRAME {i + 1:02d}"
        deg = f"{i * 45}°"
        draw.text(((fx0 + fx1) / 2 - draw.textlength(lbl, font=f_name) / 2, fy1 + 12), lbl, font=f_name, fill=(*bright, 255))
        draw.text(((fx0 + fx1) / 2 - draw.textlength(deg, font=f_desc) / 2, fy1 + 33), deg, font=f_desc, fill=(*violet, 255))

    # Footer
    draw.text((48, 778), "PALETTE: TOKYO INDIGO #1A1B26  •  NEON BLUE #7AA2F7  •  ELECTRIC CYAN #7DCFFF  •  CYBER VIOLET #BB9AF7", font=f_desc, fill=(*fg, 255))
    colophon = "built by TECHAERIS"
    draw.text((W - 48 - draw.textlength(colophon, font=f_desc), 778), colophon, font=f_desc, fill=(*muted, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="PNG", optimize=True)


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

        preview_out = script_dir.parent / "assets" / "cursor-preview.png"
        render_cursor_preview_sheet(svg_map, preview_out, tmp_path)
        print(f"Rendered cursor preview sheet -> {preview_out} ({preview_out.stat().st_size // 1024} KB)")

    print(f"Built {len(svg_map)} XCursor binaries (24/32/48px) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
