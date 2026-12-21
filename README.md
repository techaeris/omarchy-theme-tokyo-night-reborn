<div align="center">

<img src="assets/hero.webp" alt="Tokyo Night Reborn — Anime Edition Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# Tokyo Night Reborn — Anime Edition for Omarchy

**A neon Tokyo skyline, cyberpunk anime-stylized, electric cyan & violet theme built on Omarchy's official Tokyo Night palette for Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-7aa2f7?style=for-the-badge&labelColor=1a1b26)](https://omarchy.org/)
[![Mode: Dark](https://img.shields.io/badge/Mode-Dark-c0caf5?style=for-the-badge&labelColor=1a1b26)](#color-palette--stock-omarchy-tokyo-night)
[![Hyprland](https://img.shields.io/badge/Hyprland-Wayland-7dcfff?style=for-the-badge&labelColor=1a1b26)](https://hyprland.org/)
[![Strata](https://img.shields.io/badge/Strata%20%26%20Flea-Quattro%20Sync-bb9af7?style=for-the-badge&labelColor=1a1b26)](#what-is-themed)
[![License: MIT](https://img.shields.io/badge/License-MIT-9ece6a?style=for-the-badge&labelColor=1a1b26)](LICENSE)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-tokyo-night-reborn
```

</div>

---

## Overview

**Tokyo Night Reborn — Anime Edition** (`tokyo-night-reborn`) elevates Omarchy's beloved stock Tokyo Night color system into a complete, cohesive anime desktop suite for **Omarchy 4.6+**. Every surface and accent in [`colors.toml`](colors.toml) follows Omarchy's official Tokyo Night palette end to end—**Tokyo Indigo** (`#1a1b26`), **Midnight Alley** (`#16161e`), **Selection Slate** (`#292e42`), **Raised Surface** (`#414868`), **Soft Lavender Fog** (`#a9b1d6`), **Bright Moonlit Mist** (`#c0caf5`), **Neon Blue** (`#7aa2f7`), **Electric Cyan** (`#449dab` / `#7dcfff`), **Cyber Violet** (`#ad8ee6` / `#bb9af7`), **Sakura Red** (`#f7768e`), **Jade Green** (`#9ece6a`), and **Amber Lantern Gold** (`#e0af68`)—contrast-validated via `omarchy agent look theme` (`problems: none`).

Built natively on Omarchy 4.6's `colors.toml` template engine—shipping **zero `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Themed

- **Omarchy 4.6 Native Palette ([`colors.toml`](colors.toml)):** Drives Hyprland `45deg` active border gradients (`Neon Blue → Electric Cyan → Cyber Violet`), inactive borders (`#414868`), **Ghostty**, **Alacritty**, **Foot**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and RGB keyboard backlighting directly via Omarchy's template engine.
- **Omarchy 4.6 Shell & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** Skins the top bar, app launcher, Omarchy menu, notifications, OSD, polkit dialogs, background picker, and lockscreen with Tokyo Indigo & Midnight Alley surfaces, Selection Slate highlights, and Neon Blue / Electric Cyan / Cyber Violet focus rings.
- **System Monitors, Browsers & Icons ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme)):** Dedicated neon spectrum graphs for `btop`, matching Chromium/Helium browser chrome (`26,27,38`), and `Yaru-blue` icon tinting.
- **GTK 3 & GTK 4 ([`gtk.css`](gtk.css) + [`hooks/60-gtk-css-sync`](hooks/60-gtk-css-sync)):** Cohesive Tokyo Indigo views, Midnight Alley sidebars & headers, Selection Slate highlights, and Neon Blue / Electric Cyan accents across GTK 3 & GTK 4 apps.
- **File Managers (Strata & Flea):** Live **Omarchy Quattro** theme sync out of the box for both **Strata** and **Flea**, plus a standalone [`strata.toml`](strata.toml) custom palette for Strata's theme library.
- **26 Native `2880x1800` Framed Anime WebP Wallpapers (0% Distortion, Stripped Metadata):** 20 alternating Left/Right Anime-Editorial Plates (`tokyo-anime-01.webp`–`tokyo-anime-20.webp`) + 6 full-width Centered Showcase Hero Plates (`tokyo-anime-21.webp`–`tokyo-anime-26.webp`), framed by sleek neon cyber-HUD outer perimeter rails, vertical side-margin branding, the Torii & Tokyo Tower emblem crest, Tokyo Night color swatch pips, and exact `#1a1b26` outer 48px margins for seamless multi-monitor edge extension via [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh).
- **Custom Cursor Pack ([`cursors/Tokyo-Neon/`](cursors/Tokyo-Neon/)):** Dual multi-size XCursor (`24`, `32`, `48` px, 94 symlinks/aliases) + native SVG Hyprcursor (`24` `.hlc` archives) featuring a sharp dark-indigo (`#1a1b26`) cyberpunk/anime blade pointer accented in Neon Blue (`#7aa2f7`), Electric Cyan (`#7dcfff`), and Cyber Violet (`#bb9af7`), plus an **8-frame rotating neon cyber-ring wait spinner**.
- **Fastfetch Layout ([`fastfetch/`](fastfetch/)):** Minimal geometric neon Tokyo skyline + Torii gate ASCII emblem ([`fastfetch/tokyo-night-reborn.txt`](fastfetch/tokyo-night-reborn.txt)) and themed [`fastfetch/config.jsonc`](fastfetch/config.jsonc).
- **2 Lockscreen Explorer QML Presets ([`lock-designs/TokyoAnimeCenter.qml`](lock-designs/TokyoAnimeCenter.qml) & [`lock-designs/TokyoAnimeSide.qml`](lock-designs/TokyoAnimeSide.qml)):** Centered `#c0caf5` clock framed by subtle neon cyan/violet corner brackets on `#1a1b26` (`TokyoAnimeCenter.qml`) and asymmetric bottom-left cyberpunk HUD spec readout with `#7aa2f7` & `#f7768e` accents (`TokyoAnimeSide.qml`).
- **Custom ASCII Screensaver ([`screensaver/tokyo-night-reborn.txt`](screensaver/tokyo-night-reborn.txt)):** UTF-8 block-art Tokyo Tower, Torii gate & skyline silhouette paired with a crisp `TOKYO NIGHT // REBORN` wordmark sized cleanly (`69×18`) so it never wraps in a fullscreen terminal or `tte`.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Tokyo Night Reborn — Anime Edition Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6 desktop featuring framed Plate 01 (<code>tokyo-anime-01.webp</code> — Shibuya Center-Gai Neon Promenade), themed shell bar, Tokyo Night Reborn fastfetch layout, and stock Tokyo Night UI chrome</em>
</div>

---

## Wallpaper Collection (`2880x1800` Framed Anime WebP • Zero Distortion)

All **26 framed anime wallpapers** in [`backgrounds/`](backgrounds/) are rendered at native `2880x1800` (16:10) as crisp WebP (`-quality 82`, stripped metadata) with strict aspect-ratio containment (zero cropping or stretching), sleek neon cyber-HUD outer perimeter rails with vertical side-margin branding (`TOKYO NIGHT // REBORN` & `ANIME EDITION`), glowing Torii & Tokyo Tower emblem crest, katakana/kanji accents (`東京ナイト // リボーン`), Tokyo Night color swatch pips, and exact `#1a1b26` outer 48px margins for seamless multi-monitor edge extension.

| Plate 01 — Shibuya Center-Gai Promenade (Left) | Plate 07 — Kabukicho Ichibangai Arch & Red Taxi (Left) |
| :---: | :---: |
| [![Plate 01 Shibuya Center-Gai](assets/preview-anime-01.webp)](backgrounds/tokyo-anime-01.webp) | [![Plate 07 Kabukicho Red Taxi](assets/preview-anime-07.webp)](backgrounds/tokyo-anime-07.webp) |

| Plate 10 — Shibuya 109 Scramble Crossing (Right) | Plate 21 — Shibuya Center-Gai Showcase (Centered) |
| :---: | :---: |
| [![Plate 10 Shibuya 109](assets/preview-anime-10.webp)](backgrounds/tokyo-anime-10.webp) | [![Plate 21 Shibuya Center-Gai Showcase](assets/preview-anime-21.webp)](backgrounds/tokyo-anime-21.webp) |

<details>
<summary><strong>View All 26 Framed Anime Wallpapers (20 Alternating Offset Plates + 6 Centered Showcase Hero Plates)</strong></summary>

#### Offset Anime-Editorial Plates (`tokyo-anime-01.webp`–`tokyo-anime-20.webp`, Alternating Left / Right)

1. [`tokyo-anime-01.webp`](backgrounds/tokyo-anime-01.webp) — Shibuya Center-Gai // Promenade (Offset Left)
2. [`tokyo-anime-02.webp`](backgrounds/tokyo-anime-02.webp) — Kabukicho // Neon Crosswalk (Offset Right)
3. [`tokyo-anime-03.webp`](backgrounds/tokyo-anime-03.webp) — Minato-Ku // Tokyo Tower Ave (Offset Left)
4. [`tokyo-anime-04.webp`](backgrounds/tokyo-anime-04.webp) — Kabukicho // Rain Boulevard (Offset Right)
5. [`tokyo-anime-05.webp`](backgrounds/tokyo-anime-05.webp) — Ginza // Midnight Boulevard (Offset Left)
6. [`tokyo-anime-06.webp`](backgrounds/tokyo-anime-06.webp) — Asakusa // Quiet Lantern Alley (Offset Right)
7. [`tokyo-anime-07.webp`](backgrounds/tokyo-anime-07.webp) — Kabukicho // Ichibangai Arch & Red Taxi (Offset Left)
8. [`tokyo-anime-08.webp`](backgrounds/tokyo-anime-08.webp) — Shibuya // Violet Karaoke Canyon (Offset Right)
9. [`tokyo-anime-09.webp`](backgrounds/tokyo-anime-09.webp) — Shinjuku // Midnight Rain Glow (Offset Left)
10. [`tokyo-anime-10.webp`](backgrounds/tokyo-anime-10.webp) — Shibuya 109 // Neon Scramble (Offset Right)
11. [`tokyo-anime-11.webp`](backgrounds/tokyo-anime-11.webp) — Omoide Yokocho // Lantern Alley (Offset Left)
12. [`tokyo-anime-12.webp`](backgrounds/tokyo-anime-12.webp) — Tokyo // Misty Rail Crossing (Offset Right)
13. [`tokyo-anime-13.webp`](backgrounds/tokyo-anime-13.webp) — Shinjuku // Izakaya Reflections (Offset Left)
14. [`tokyo-anime-14.webp`](backgrounds/tokyo-anime-14.webp) — Shibuya // Scramble Intersection (Offset Right)
15. [`tokyo-anime-15.webp`](backgrounds/tokyo-anime-15.webp) — Shibuya // Midnight JDM Meet (Offset Left)
16. [`tokyo-anime-16.webp`](backgrounds/tokyo-anime-16.webp) — Tokyo // Overpass Night Drift (Offset Right)
17. [`tokyo-anime-17.webp`](backgrounds/tokyo-anime-17.webp) — Shinjuku East // Neon Canyon (Offset Left)
18. [`tokyo-anime-18.webp`](backgrounds/tokyo-anime-18.webp) — Shinjuku // Crimson Chochin (Offset Right)
19. [`tokyo-anime-19.webp`](backgrounds/tokyo-anime-19.webp) — Akihabara // Tokyo Radio Arcade (Offset Left)
20. [`tokyo-anime-20.webp`](backgrounds/tokyo-anime-20.webp) — Shibuya Hyakkendana // Signage (Offset Right)

#### Centered Showcase Hero Plates (`tokyo-anime-21.webp`–`tokyo-anime-26.webp`)

21. [`tokyo-anime-21.webp`](backgrounds/tokyo-anime-21.webp) — Showcase: Shibuya Center-Gai // Promenade
22. [`tokyo-anime-22.webp`](backgrounds/tokyo-anime-22.webp) — Showcase: Kabukicho // Ichibangai Arch & Red Taxi
23. [`tokyo-anime-23.webp`](backgrounds/tokyo-anime-23.webp) — Showcase: Shibuya 109 // Neon Scramble
24. [`tokyo-anime-24.webp`](backgrounds/tokyo-anime-24.webp) — Showcase: Omoide Yokocho // Lantern Alley
25. [`tokyo-anime-25.webp`](backgrounds/tokyo-anime-25.webp) — Showcase: Shinjuku East // Neon Canyon
26. [`tokyo-anime-26.webp`](backgrounds/tokyo-anime-26.webp) — Showcase: Akihabara // Tokyo Radio Arcade

</details>

---

## Color Palette — Stock Omarchy Tokyo Night

All foreground and semantic accent colors are contrast-validated on **Tokyo Indigo** (`#1a1b26`) via `omarchy agent look theme` (`problems: none`). `dark_foreground` is gently lifted along the exact Tokyo Night indigo hue (`#626c9a`, `3.38:1`) to exceed Omarchy's `3:1` readability floor while preserving stock `#565f89` as `muted`.

| Role | Name | Hex | Contrast on `#1a1b26` |
| :--- | :--- | :---: | :---: |
| Background (`color0`) | Tokyo Indigo | `#1a1b26` | — |
| Dark / Secondary Surface | Midnight Alley | `#16161e` | — |
| Selection Background | Selection Slate | `#292e42` | `6.36:1` (fg on sel) |
| Raised Surface (`color8`) | Raised Indigo | `#414868` | — |
| Foreground (`color7`) | Soft Lavender Fog | `#a9b1d6` | `8.10:1` (AAA) |
| Bright Foreground (`color15`) | Bright Moonlit Mist | `#c0caf5` | `10.59:1` (AAA) |
| Muted | Muted Indigo | `#565f89` | `2.76:1` (UI muted) |
| Dark Foreground | Lifted Indigo | `#626c9a` | `3.38:1` (AA-Large) |
| Accent / Blue (`color4` / `color12`) | Neon Blue | `#7aa2f7` | `6.79:1` (AA+) |
| Red (`color1` / `color9`) | Sakura Red | `#f7768e` | `6.46:1` (AA+) |
| Green (`color2` / `color10`) | Jade Signal Green | `#9ece6a` | `9.35:1` (AAA) |
| Yellow (`color3` / `color11`) | Amber Lantern Gold | `#e0af68` | `8.55:1` (AAA) |
| Magenta (`color5` / `color13`) | Soft Magenta / Cyber Violet | `#ad8ee6` / `#bb9af7` | `6.34:1` / `7.39:1` (AA+/AAA) |
| Cyan (`color6` / `color14`) | Deep Cyan / Electric Cyan | `#449dab` / `#7dcfff` | `5.42:1` / `9.96:1` (AA/AAA) |

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-tokyo-night-reborn
```

### Option 2: Manual / Full Local Install (Includes Multi-Monitor Adapter, GTK Hook & Strata Palette)

```bash
git clone https://github.com/techaeris/omarchy-theme-tokyo-night-reborn.git
cd omarchy-theme-tokyo-night-reborn
./install.sh
omarchy-theme-set tokyo-night-reborn
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

### Bundled Companion Extras

#### 1. `Tokyo-Neon` Custom Cursor Pack (XCursor + Hyprcursor)

<div align="center">
  <img src="assets/cursor-preview.png" alt="Tokyo-Neon Custom Cursor Pack Preview — Dark-Indigo Cyberpunk Pointer, Neon Reticle & 8-Frame Rotating Cyber-Ring Wait Spinner" width="100%" />
  <br />
  <em>Dual multi-size XCursor (24/32/48px) &amp; native SVG Hyprcursor (<code>.hlc</code>) pack in Tokyo Indigo (<code>#1a1b26</code>) accented with Neon Blue (<code>#7aa2f7</code>), Electric Cyan (<code>#7dcfff</code>), and Cyber Violet (<code>#bb9af7</code>)</em>
</div>

<br />

```bash
mkdir -p ~/.local/share/icons
cp -a cursors/Tokyo-Neon ~/.local/share/icons/
hyprctl setcursor Tokyo-Neon 24
```

#### 2. Custom Tokyo Night Reborn Fastfetch Layout

```bash
mkdir -p ~/.config/fastfetch
cp fastfetch/tokyo-night-reborn.txt fastfetch/config.jsonc ~/.config/fastfetch/
```

#### 3. Lockscreen Explorer QML Designs (`TokyoAnimeCenter.qml` & `TokyoAnimeSide.qml`)

| Centered Neon Brackets (`TokyoAnimeCenter.qml`) | Asymmetric Cyber HUD (`TokyoAnimeSide.qml`) |
| :---: | :---: |
| ![TokyoAnimeCenter Lockscreen](assets/lockscreen-tokyo-anime-center.webp) | ![TokyoAnimeSide Lockscreen](assets/lockscreen-tokyo-anime-side.webp) |

<div align="center">
  <em>Two optional Lockscreen Explorer presets: Centered <code>#c0caf5</code> Clock framed by Neon Cyan &amp; Cyber Violet corner brackets on <code>#1a1b26</code> over Showcase Plate 21 (<code>TokyoAnimeCenter.qml</code>) &amp; Asymmetric Bottom-Left Cyberpunk HUD Spec Readout with <code>#7aa2f7</code> &amp; <code>#f7768e</code> accents over Plate 10 (<code>TokyoAnimeSide.qml</code>)</em>
</div>

<br />

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/TokyoAnimeCenter.qml lock-designs/TokyoAnimeSide.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

#### 4. Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="Tokyo Night Reborn — Anime Edition Custom ASCII Screensaver Preview" width="100%" />
  <br />
  <em>Custom Omarchy 4.6+ UTF-8 block-art screensaver (<code>screensaver/tokyo-night-reborn.txt</code>) featuring a Tokyo Tower, neon Torii gate &amp; skyline silhouette paired with a crisp <code>TOKYO NIGHT // REBORN</code> wordmark sized cleanly (<code>69×18</code>) so it never wraps</em>
</div>

<br />

```bash
mkdir -p ~/.config/omarchy/branding
cp screensaver/tokyo-night-reborn.txt ~/.config/omarchy/branding/screensaver.txt
omarchy-launch-screensaver force
```

#### 5. Discord / Vencord Theme

A self-contained [`vencord.theme.css`](vencord.theme.css) theme file (compatible with **Vencord**, **Vesktop**, and **BetterDiscord**, with zero external `@import` dependencies) is included at the repository root to match **Tokyo Night Reborn**'s midnight indigo surfaces and electric blue/cyan accents.

1. Drop [`vencord.theme.css`](vencord.theme.css) into your Discord client's `themes/` folder (for example `~/.config/vesktop/themes/`, `~/.config/Vencord/themes/`, or `~/.config/BetterDiscord/themes/`):
   ```bash
   # Example for Vesktop (adjust path for Vencord or BetterDiscord)
   mkdir -p ~/.config/vesktop/themes
   cp vencord.theme.css ~/.config/vesktop/themes/tokyo-night-reborn.theme.css
   ```
2. Open Discord/Vesktop → **Settings → Themes** (or **Vencord → Themes**) and enable **Tokyo Night Reborn**.

---

## License & Attribution

All theme configuration files, color palette definitions (`colors.toml`, `shell.toml`, `btop.theme`, `strata.toml`, `waybar.css`, `gtk.css`, `chromium.theme`, `icons.theme`), installation hooks (`hooks/`), wallpaper generator and multi-monitor adaptation scripts (`scripts/`), custom `Tokyo-Neon` cursor builder and pack (`cursors/`), Lockscreen Explorer QML presets (`lock-designs/`), `fastfetch` ASCII emblem and configuration (`fastfetch/`), custom ASCII screensaver (`screensaver/`), and original anime-edition wallpaper framing & branding artwork are released under the **[MIT License](LICENSE)**.

---

<div align="center">
  <em>built by TECHAERIS</em>
</div>
