#!/usr/bin/env bash
# Seamless borderless multi-monitor & aspect-ratio wallpaper adapter for Omarchy / Hyprland.
# Tokyo Night Reborn — Anime Edition — defaults to Tokyo Indigo (#1a1b26) edge extension.
#
# Dynamically inspects all active outputs via `hyprctl monitors -j` (respecting
# resolution and rotation transform), leaves monitors matching the wallpaper's
# native aspect ratio untouched, and caches seamless edge-blended canvases in
# "$HOME/.cache/omarchy-bg-adapted/" for mismatched aspect ratios (16:9, 21:9,
# 32:9 ultrawide, portrait, etc.) with zero borders, zero lines, and zero cropping.
#
# Supports Omarchy 4.6+ (omarchy-shell), swww, hyprpaper, and swaybg.
# Optional --watch mode listens to Hyprland IPC hotplug events (.socket2.sock).

set -euo pipefail

CACHE_DIR="$HOME/.cache/omarchy-bg-adapted"
OVERRIDES_FILE="$CACHE_DIR/overrides.json"
LOCK_FILE="${XDG_RUNTIME_DIR:-/tmp}/omarchy-adapt-wallpapers.lock"
DEFAULT_BG_COLOR="#1a1b26"
ASPECT_TOLERANCE="0.02"
ADAPT_MODE="seamless-edge-v1"

VERBOSE=0
WATCH=0
IMAGE_ARG=""

usage() {
  cat <<'EOF'
Usage: adapt-wallpapers.sh [OPTIONS]

Options:
  --image <path>   Adapt a specific wallpaper image instead of the active background
  --watch          Listen to Hyprland IPC monitor hotplug events (.socket2.sock)
  -v, --verbose    Print per-monitor adaptation details
  -h, --help       Show this help message
EOF
}

log() {
  if (( VERBOSE )); then
    printf '[adapt-wallpapers] %s\n' "$*"
  fi
}

warn() {
  printf '[adapt-wallpapers] %s\n' "$*" >&2
}

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    warn "Required dependency '$1' not found in PATH."
    return 1
  fi
}

is_video_path() {
  local lower="${1,,}"
  [[ "$lower" =~ \.(mp4|m4v|mov|webm|mkv|avi)$ ]]
}

resolve_current_wallpaper() {
  local candidate=""
  if [[ -n "$IMAGE_ARG" ]]; then
    candidate="$(realpath -e -- "$IMAGE_ARG" 2>/dev/null || true)"
  else
    local link
    for link in \
      "$HOME/.local/state/omarchy/current/background" \
      "$HOME/.config/omarchy/current/background"; do
      if [[ -e "$link" ]]; then
        candidate="$(realpath -e -- "$link" 2>/dev/null || true)"
        [[ -n "$candidate" ]] && break
      fi
    done
  fi

  [[ -f "$candidate" ]] || return 1
  [[ "$candidate" == *"/background-transitions/"* ]] && return 1
  printf '%s\n' "$candidate"
}

sample_edge_color() {
  local src="$1"
  local sampled
  sampled="$(magick "$src" -format '%[pixel:p{2,2}]' info: 2>/dev/null || true)"
  if [[ -n "$sampled" ]]; then
    printf '%s\n' "$sampled"
  else
    printf '%s\n' "$DEFAULT_BG_COLOR"
  fi
}

adapt_image() {
  local src="$1"
  local target_w="$2"
  local target_h="$3"

  mkdir -p "$CACHE_DIR"
  local base cache_name cached_path sig_file expected_sig current_sig
  base="$(basename -- "$src")"
  cache_name="${target_w}x${target_h}_${base}"
  cached_path="$CACHE_DIR/$cache_name"
  sig_file="$CACHE_DIR/.${cache_name}.sig"

  expected_sig="$(stat -Lc '%Y:%s' -- "$src" 2>/dev/null || echo '0:0')|${src}|${target_w}x${target_h}|${ADAPT_MODE}"
  current_sig="$(cat "$sig_file" 2>/dev/null || true)"

  if [[ -f "$cached_path" && "$current_sig" == "$expected_sig" ]]; then
    ADAPT_RESULT="$cached_path"
    ADAPT_GENERATED=0
    return 0
  fi

  local canvas_w canvas_h viewport tmp_path ext
  canvas_w=$(( target_w / 4 ))
  canvas_h=$(( target_h / 4 ))
  (( canvas_w < 1 )) && canvas_w=1
  (( canvas_h < 1 )) && canvas_h=1
  viewport="${canvas_w}x${canvas_h}-%[fx:floor((${canvas_w}-w)/2)]-%[fx:floor((${canvas_h}-h)/2)]"

  tmp_path="$CACHE_DIR/.tmp.$$.${cache_name}"
  ext="${src##*.}"
  ext="${ext,,}"

  local -a quality_args=()
  if [[ "$ext" == "jpg" || "$ext" == "jpeg" ]]; then
    quality_args=(-sampling-factor 4:4:4 -quality 95)
  elif [[ "$ext" == "webp" ]]; then
    quality_args=(-quality 82)
  fi

  if ! magick "$src" \
    -resize "${target_w}x${target_h}" \
    -write mpr:art \
    -scale "${canvas_w}x${canvas_h}" \
    -set option:distort:viewport "$viewport" \
    -virtual-pixel Edge -distort SRT 0 +repage \
    -blur 0x4 -resize "${target_w}x${target_h}!" \
    mpr:art -gravity center -composite \
    "${quality_args[@]}" \
    "$tmp_path" 2>/dev/null; then
    local edge_color
    edge_color="$(sample_edge_color "$src")"
    if ! magick "$src" \
      -resize "${target_w}x${target_h}" \
      -background "$edge_color" \
      -gravity center \
      -extent "${target_w}x${target_h}" \
      "${quality_args[@]}" \
      "$tmp_path"; then
      rm -f "$tmp_path"
      return 1
    fi
  fi

  mv -f "$tmp_path" "$cached_path"
  printf '%s\n' "$expected_sig" >"$sig_file"
  ADAPT_RESULT="$cached_path"
  ADAPT_GENERATED=1
  return 0
}

apply_wallpapers() {
  local src="$1"
  local generated_any="$2"
  shift 2

  local -a pairs=("$@")
  local -a swaybg_args=()
  local overrides_json="{}"

  local i out img
  for (( i = 0; i < ${#pairs[@]}; i += 2 )); do
    out="${pairs[$i]}"
    img="${pairs[$((i + 1))]}"
    swaybg_args+=(-o "$out" -i "$img" -m fill)
    if [[ "$img" != "$src" ]]; then
      overrides_json="$(jq -cn --argjson obj "$overrides_json" --arg k "$out" --arg v "$img" '$obj + {($k): $v}')"
    fi
  done

  mkdir -p "$CACHE_DIR"
  local tmp_overrides="$CACHE_DIR/.overrides.json.tmp.$$"
  jq -n --arg source "$src" --argjson outputs "$overrides_json" \
    '{source: $source, outputs: $outputs}' >"$tmp_overrides"
  mv -f "$tmp_overrides" "$OVERRIDES_FILE"

  if command -v omarchy-shell >/dev/null 2>&1; then
    local payload
    payload="$(jq -cn \
      --arg source "$src" \
      --argjson outputs "$overrides_json" \
      --argjson generated "$( (( generated_any )) && echo true || echo false )" \
      '{source: $source, outputs: $outputs, generated: $generated}')"
    if omarchy-shell -q background setOutputOverrides "$payload" 2>/dev/null; then
      log "Applied per-output overrides via omarchy-shell"
    fi
  fi

  if command -v swww >/dev/null 2>&1 && pgrep -x swww-daemon >/dev/null 2>&1; then
    for (( i = 0; i < ${#pairs[@]}; i += 2 )); do
      swww img -o "${pairs[$i]}" "${pairs[$((i + 1))]}" >/dev/null 2>&1 || true
    done
    log "Applied per-output wallpapers via swww"
    return 0
  fi

  if command -v hyprpaper >/dev/null 2>&1 && pgrep -x hyprpaper >/dev/null 2>&1; then
    for (( i = 0; i < ${#pairs[@]}; i += 2 )); do
      hyprctl hyprpaper preload "${pairs[$((i + 1))]}" >/dev/null 2>&1 || true
      hyprctl hyprpaper wallpaper "${pairs[$i]},${pairs[$((i + 1))]}" >/dev/null 2>&1 || true
    done
    log "Applied per-output wallpapers via hyprpaper"
    return 0
  fi

  if command -v swaybg >/dev/null 2>&1 && { pgrep -x swaybg >/dev/null 2>&1 || ! pgrep -f 'quickshell.*/omarchy/shell' >/dev/null 2>&1; }; then
    pkill -x swaybg >/dev/null 2>&1 || true
    nohup swaybg "${swaybg_args[@]}" >/dev/null 2>&1 &
    log "Applied per-output wallpapers via swaybg"
    return 0
  fi
}

sync_once() {
  require_cmd hyprctl || return 1
  require_cmd jq || return 1
  require_cmd magick || return 1

  exec 9>"$LOCK_FILE"
  flock 9

  local src
  if ! src="$(resolve_current_wallpaper)"; then
    log "No active still wallpaper found; skipping."
    return 0
  fi

  if is_video_path "$src"; then
    log "Active background is a video ($(basename -- "$src")); skipping adaptation."
    apply_wallpapers "$src" 0
    return 0
  fi

  local dims src_w src_h
  dims="$(magick identify -ping -format '%w %h' -- "$src" 2>/dev/null || true)"
  read -r src_w src_h <<<"$dims"
  if [[ -z "${src_w:-}" || -z "${src_h:-}" || "$src_w" -le 0 || "$src_h" -le 0 ]]; then
    warn "Could not read image dimensions for $src"
    return 1
  fi

  local monitors_json
  monitors_json="$(hyprctl monitors -j 2>/dev/null || echo '[]')"

  local -a output_pairs=()
  local generated_any=0
  local mon_name mon_w mon_h mon_transform eff_w eff_h aspect_matches

  while IFS=$'\t' read -r mon_name mon_w mon_h mon_transform; do
    [[ -n "$mon_name" ]] || continue
    eff_w="$mon_w"
    eff_h="$mon_h"
    if (( mon_transform % 2 == 1 )); then
      eff_w="$mon_h"
      eff_h="$mon_w"
    fi
    (( eff_w > 0 && eff_h > 0 )) || continue

    aspect_matches="$(awk -v sw="$src_w" -v sh="$src_h" -v mw="$eff_w" -v mh="$eff_h" -v tol="$ASPECT_TOLERANCE" \
      'BEGIN { d = (mw / mh) - (sw / sh); if (d < 0) d = -d; print (d <= tol) ? 1 : 0 }')"

    if (( aspect_matches )); then
      log "$mon_name (${eff_w}x${eff_h}): native aspect ratio — using original $(basename -- "$src")"
      output_pairs+=("$mon_name" "$src")
    else
      ADAPT_RESULT=""
      ADAPT_GENERATED=0
      if adapt_image "$src" "$eff_w" "$eff_h"; then
        (( ADAPT_GENERATED )) && generated_any=1
        log "$mon_name (${eff_w}x${eff_h}): $( (( ADAPT_GENERATED )) && echo generated || echo cached ) -> $ADAPT_RESULT"
        output_pairs+=("$mon_name" "$ADAPT_RESULT")
      else
        output_pairs+=("$mon_name" "$src")
      fi
    fi
  done < <(jq -r '.[] | select(.disabled != true) | [.name, .width, .height, (.transform // 0)] | @tsv' <<<"$monitors_json")

  (( ${#output_pairs[@]} > 0 )) || return 0
  apply_wallpapers "$src" "$generated_any" "${output_pairs[@]}"
}

find_hyprland_socket2() {
  local runtime_dir="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
  if [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]]; then
    local sock="$runtime_dir/hypr/$HYPRLAND_INSTANCE_SIGNATURE/.socket2.sock"
    if [[ -S "$sock" ]]; then
      printf '%s\n' "$sock"
      return 0
    fi
  fi
  local latest
  latest="$(find "$runtime_dir/hypr" -maxdepth 2 -name '.socket2.sock' -type s 2>/dev/null | head -n 1 || true)"
  if [[ -S "${latest:-}" ]]; then
    printf '%s\n' "$latest"
    return 0
  fi
  return 1
}

watch_hotplug() {
  sync_once || true

  while true; do
    local sock
    if ! sock="$(find_hyprland_socket2)"; then
      sleep 2
      continue
    fi

    log "Listening for Hyprland monitor hotplug events on $sock"
    if command -v socat >/dev/null 2>&1; then
      while IFS= read -r line; do
        case "$line" in
          monitoradded\>\>* | monitoraddedv2\>\>* | monitorremoved\>\>* | monitorremovedv2\>\>*)
            log "Monitor hotplug event: $line"
            sleep 0.3
            sync_once || true
            ;;
        esac
      done < <(socat -U - "UNIX-CONNECT:$sock" 2>/dev/null || true)
    elif command -v python3 >/dev/null 2>&1; then
      python3 - "$sock" <<'PY' | while IFS= read -r line; do
import socket, sys
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(sys.argv[1])
buf = ""
while True:
    chunk = s.recv(4096)
    if not chunk:
        break
    buf += chunk.decode("utf-8", errors="replace")
    while "\n" in buf:
        line, buf = buf.split("\n", 1)
        print(line, flush=True)
PY
        case "$line" in
          monitoradded\>\>* | monitoraddedv2\>\>* | monitorremoved\>\>* | monitorremovedv2\>\>*)
            log "Monitor hotplug event: $line"
            sleep 0.3
            sync_once || true
            ;;
        esac
      done
    else
      warn "Neither 'socat' nor 'python3' is available for --watch mode."
      return 1
    fi

    sleep 1
  done
}

while (( $# > 0 )); do
  case "$1" in
    --image)
      [[ $# -ge 2 ]] || { warn "--image requires a path"; exit 1; }
      IMAGE_ARG="$2"
      shift 2
      ;;
    --watch)
      WATCH=1
      shift
      ;;
    -v | --verbose)
      VERBOSE=1
      shift
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      warn "Unknown option: $1"
      usage >&2
      exit 1
      ;;
  esac
done

if (( WATCH )); then
  watch_hotplug
else
  sync_once
fi
