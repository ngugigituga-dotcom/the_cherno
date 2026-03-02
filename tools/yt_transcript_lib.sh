#!/usr/bin/env bash
set -euo pipefail

# --- helpers ---
slugify() {
  # Safe-ish folder name from arbitrary text
  # - keep alnum, space, dot, dash, underscore
  # - collapse spaces to underscore
  echo "$1" \
    | tr -cd '[:alnum:][:space:]._-' \
    | sed -E 's/[[:space:]]+/_/g; s/_+/_/g; s/^_+|_+$//g'
}

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Missing required command: $1" >&2
    exit 2
  }
}

vtt_to_text() {
  # Convert VTT/SRT-ish subtitles to a readable plain transcript.
  # Usage: vtt_to_text <input.vtt> <output.txt>
  local in="$1"
  local out="$2"

  # Remove WEBVTT header, timestamps, cue numbers, and styling lines; keep only text.
  # Also de-duplicate blank lines and trim.
  sed -E \
    -e 's/\r$//' \
    -e '/^WEBVTT/d' \
    -e '/^Kind:/d' \
    -e '/^Language:/d' \
    -e '/^[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3} --> /d' \
    -e '/^[0-9]{2}:[0-9]{2}\.[0-9]{3} --> /d' \
    -e '/^NOTE/d' \
    -e '/^STYLE/d' \
    -e '/^REGION/d' \
    -e '/^[[:space:]]*$/d' \
    "$in" \
    | sed -E 's/<[^>]+>//g' \
    | awk 'NF {print}' \
    > "$out"
}

write_meta() {
  # Usage: write_meta <meta.json> <url> <channel> <title> <upload_date> <duration_string>
  local meta="$1" url="$2" channel="$3" title="$4" upload_date="$5" duration="$6"
  cat > "$meta" <<EOF
{
  "url": "$(printf '%s' "$url" | sed 's/"/\\"/g')",
  "channel": "$(printf '%s' "$channel" | sed 's/"/\\"/g')",
  "title": "$(printf '%s' "$title" | sed 's/"/\\"/g')",
  "upload_date": "$(printf '%s' "$upload_date" | sed 's/"/\\"/g')",
  "duration": "$(printf '%s' "$duration" | sed 's/"/\\"/g')"
}
EOF
}