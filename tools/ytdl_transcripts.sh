#!/usr/bin/env bash
set -euo pipefail

# Downloads captions for one or more YouTube URLs, cleans to text, and organizes by channel/video.
#
# Usage:
#   tools/ytdl_transcripts.sh --lang en <URL1> [URL2 ...]
#
# Output structure:
#   transcripts/<channel_slug>/<video_slug>/
#     - meta.json
#     - captions.vtt (if available)
#     - transcript.txt

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=tools/yt_transcript_lib.sh
source "$SCRIPT_DIR/yt_transcript_lib.sh"

need_cmd yt-dlp
need_cmd sed
need_cmd awk
need_cmd tr
need_cmd mkdir
need_cmd rm
need_cmd ls

LANG="en"
OUT_ROOT="transcripts"

usage() {
  echo "Usage: $0 [--lang <code>] <URL1> [URL2 ...]"
  echo "Example: $0 --lang en https://youtube.com/watch?v=VIDEO_ID"
}

if [[ $# -lt 1 ]]; then
  usage
  exit 1
fi

# parse args
URLS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --lang)
      LANG="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      URLS+=("$1")
      shift
      ;;
  esac
done

mkdir -p "$OUT_ROOT"

for url in "${URLS[@]}"; do
  echo "==> Processing: $url"

  # Query metadata first
  title="$(yt-dlp --print "%(title)s" "$url" | head -n 1)"
  channel="$(yt-dlp --print "%(channel)s" "$url" | head -n 1)"
  upload_date="$(yt-dlp --print "%(upload_date)s" "$url" | head -n 1)"
  duration="$(yt-dlp --print "%(duration_string)s" "$url" | head -n 1)"

  channel_slug="$(slugify "$channel")"
  video_slug="$(slugify "$title")"

  out_dir="$OUT_ROOT/$channel_slug/$video_slug"
  mkdir -p "$out_dir"

  meta="$out_dir/meta.json"
  write_meta "$meta" "$url" "$channel" "$title" "$upload_date" "$duration"

  # Download captions
  # Prefer human captions if they exist, else auto-subs. Keep as VTT.
  #
  # Notes:
  # - --write-subs fetches provided subtitles (human-made).
  # - --write-auto-subs fetches auto-generated subtitles.
  # - --sub-lang chooses language.
  # - --skip-download prevents video download.
  # - --output sets consistent name.
  #
  # We'll try provided subs first; if none downloaded, try auto-subs.
  rm -f "$out_dir/captions."*.vtt "$out_dir/captions."*.srt 2>/dev/null || true

  set +e
  yt-dlp \
    --write-subs \
    --sub-lang "$LANG" \
    --skip-download \
    --sub-format vtt \
    -o "$out_dir/captions.%(ext)s" \
    "$url" >/dev/null 2>&1
  rc1=$?
  set -e

  vtt_file=""
  if ls "$out_dir"/captions.vtt >/dev/null 2>&1; then
    vtt_file="$out_dir/captions.vtt"
  else
    # Some builds output captions.<lang>.vtt. Catch that too.
    found="$(ls "$out_dir"/captions.*.vtt 2>/dev/null | head -n 1 || true)"
    if [[ -n "${found:-}" ]]; then vtt_file="$found"; fi
  fi

  if [[ -z "$vtt_file" ]]; then
    echo "    No human subtitles found; trying auto-subs..."
    yt-dlp \
      --write-auto-subs \
      --sub-lang "$LANG" \
      --skip-download \
      --sub-format vtt \
      -o "$out_dir/captions.%(ext)s" \
      "$url" >/dev/null 2>&1 || true

    if ls "$out_dir"/captions.vtt >/dev/null 2>&1; then
      vtt_file="$out_dir/captions.vtt"
    else
      found="$(ls "$out_dir"/captions.*.vtt 2>/dev/null | head -n 1 || true)"
      if [[ -n "${found:-}" ]]; then vtt_file="$found"; fi
    fi
  fi

  if [[ -z "$vtt_file" ]]; then
    echo "    WARNING: No captions available for lang='$LANG' (skipping transcript)."
    continue
  fi

  # Normalize filename
  if [[ "$vtt_file" != "$out_dir/captions.vtt" ]]; then
    cp -f "$vtt_file" "$out_dir/captions.vtt"
    vtt_file="$out_dir/captions.vtt"
  fi

  # Clean transcript
  txt="$out_dir/transcript.txt"
  vtt_to_text "$vtt_file" "$txt"

  echo "    Saved: $txt"
done

echo
echo "Done. Search with:"
echo "  rg -n \"<term>\" transcripts/"