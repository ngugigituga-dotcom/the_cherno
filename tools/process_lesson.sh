#!/usr/bin/env bash
# tools/process_lesson.sh
set -euo pipefail

# Usage:
#   tools/process_lesson.sh 01 "https://youtube.com/watch?v=VIDEO_ID" en
#
# Outputs:
#   course/notes/lesson_01.md
#   course/raw/lesson_01.* (downloaded)
#   course/processed/lesson_01.mkv (final playable)
#   course/processed/lesson_01.ffmeta (chapters)

LESSON_NUM="${1:-}"
URL="${2:-}"
LANG="${3:-en}"

if [[ -z "$LESSON_NUM" || -z "$URL" ]]; then
  echo "Usage: $0 <lesson_num> <youtube_url> [lang]"
  echo "Example: $0 01 https://youtube.com/watch?v=VIDEO_ID en"
  exit 1
fi

need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing: $1" >&2; exit 2; }; }
need yt-dlp
need ffmpeg
need python3

mkdir -p course/raw course/notes course/processed

RAW_BASE="course/raw/lesson_${LESSON_NUM}"
NOTE_MD="course/notes/lesson_${LESSON_NUM}.md"
FFMETA="course/processed/lesson_${LESSON_NUM}.ffmeta"
FINAL="course/processed/lesson_${LESSON_NUM}.mkv"

echo "==> Downloading video (best mp4/webm) to ${RAW_BASE}..."
# Download best video+audio; output extension determined by yt-dlp.
yt-dlp -f "bv*+ba/b" -o "${RAW_BASE}.%(ext)s" "$URL"

RAW_VIDEO="$(ls -1 ${RAW_BASE}.* | head -n 1)"
echo "    Raw video: $RAW_VIDEO"

echo "==> Downloading captions (prefer human subs, else auto) lang=${LANG}..."
# We will store captions as VTT, named lesson_XX.<lang>.vtt if produced
yt-dlp --write-subs --sub-lang "$LANG" --skip-download --sub-format vtt -o "${RAW_BASE}.%(ext)s" "$URL" >/dev/null 2>&1 || true
yt-dlp --write-auto-subs --sub-lang "$LANG" --skip-download --sub-format vtt -o "${RAW_BASE}.%(ext)s" "$URL" >/dev/null 2>&1 || true

VTT_FILE="$(ls -1 ${RAW_BASE}*.vtt 2>/dev/null | head -n 1 || true)"
if [[ -z "${VTT_FILE}" ]]; then
  echo "WARNING: No VTT captions found for lang=${LANG}. Proceeding without subtitles."
fi

echo "==> Generating study guide markdown: ${NOTE_MD} ..."
if [[ -n "${VTT_FILE}" ]]; then
  python3 tools/make_study_guide.py "$VTT_FILE" --title "Lesson ${LESSON_NUM}" --block-seconds 150 -o "$NOTE_MD"
else
  # If no VTT, you still get a minimal placeholder guide (no timestamps)
  cat > "$NOTE_MD" <<EOF
# Lesson ${LESSON_NUM}

No captions were available to generate timestamped sections.

## How to use
- Watch in 5–10 minute chunks
- Pause and write recall notes
- Implement 1 checkpoint per chunk
EOF
fi

echo "==> Building chapter metadata from guide: ${FFMETA} ..."
if grep -qE '^###\s+[0-9]+\.\s+\[[0-9]{2}:[0-9]{2}:[0-9]{2}\s+[–-]\s+[0-9]{2}:[0-9]{2}:[0-9]{2}\]' "$NOTE_MD"; then
  python3 tools/guide_to_chapters.py "$NOTE_MD" -o "$FFMETA"
else
  echo "WARNING: Guide has no timestamped headings; skipping chapters."
  : > "$FFMETA"
fi

echo "==> Muxing final MKV: ${FINAL} ..."
# Mux:
# - input 0: raw video
# - input 1: chapters metadata (if present)
# - input 2: subtitles (optional)
#
# If no subtitles or chapters, still produces MKV.
if [[ -s "$FFMETA" && -n "${VTT_FILE}" ]]; then
  ffmpeg -y \
    -i "$RAW_VIDEO" \
    -i "$FFMETA" \
    -i "$VTT_FILE" \
    -map 0:v -map 0:a? -map 2:0 \
    -c copy \
    -c:s srt \
    -metadata:s:s:0 language="$LANG" \
    -map_metadata 1 \
    "$FINAL"
elif [[ -s "$FFMETA" ]]; then
  ffmpeg -y \
    -i "$RAW_VIDEO" \
    -i "$FFMETA" \
    -map 0:v -map 0:a? \
    -c copy \
    -map_metadata 1 \
    "$FINAL"
elif [[ -n "${VTT_FILE}" ]]; then
  ffmpeg -y \
    -i "$RAW_VIDEO" \
    -i "$VTT_FILE" \
    -map 0:v -map 0:a? -map 1:0 \
    -c copy \
    -c:s srt \
    -metadata:s:s:0 language="$LANG" \
    "$FINAL"
else
  ffmpeg -y -i "$RAW_VIDEO" -c copy "$FINAL"
fi

echo
echo "DONE:"
echo "  Video:  $FINAL"
echo "  Guide:  $NOTE_MD"
echo
echo "Play:"
echo "  mpv \"$FINAL\""
echo "Optional autopause per chapter:"
echo "  mpv --script=tools/mpv_autopause_chapters.lua \"$FINAL\""
