#!/bin/bash
# tools/launch_gui.sh - Launch the GUI player for a specific lesson
#
# Usage:
#   tools/launch_gui.sh <lesson_id> [--autopause]
#
# Example:
#   tools/launch_gui.sh 01
#   tools/launch_gui.sh 03 --autopause
#
# Expects directory structure:
#   course/processed/lesson_XX.mkv      (video with embedded chapters + subtitles)
#   course/notes/lesson_XX.md  OR study_guides/..._study_guide.md (lesson guide markdown)
#   course/checkpoints/lesson_XX.md    (auto-created if missing)

set -euo pipefail

# Configuration
COURSE_DIR="course"
PROCESSED_DIR="$COURSE_DIR/processed"
NOTES_DIR="$COURSE_DIR/notes"
STUDY_GUIDES_DIR="study_guides"
GUI_PLAYER="gui_player/player.py"

# Parse arguments
LESSON_ID="${1:-}"
AUTOPAUSE_FLAG=""

if [[ -z "$LESSON_ID" ]]; then
  echo "Usage: $0 <lesson_id> [--autopause]"
  echo "Example: $0 01"
  exit 1
fi

# Strip leading zeros for search, but keep 2-digit format for filenames
LESSON_NUM=$(echo "$LESSON_ID" | sed 's/^0*//')
LESSON_ID_PADDED=$(printf "%02d" "$LESSON_NUM")

# Check for --autopause flag
shift || true
if [[ "${1:-}" == "--autopause" ]]; then
  AUTOPAUSE_FLAG="--autopause"
fi

# --- Find video file
VIDEO_PATH="$PROCESSED_DIR/lesson_${LESSON_ID_PADDED}.mkv"
if [[ ! -f "$VIDEO_PATH" ]]; then
  echo "ERROR: Video not found: $VIDEO_PATH"
  echo "Run process_lesson.sh first to create it."
  exit 2
fi

# --- Find study guide markdown
# Look in course/notes/ first, fallback to study_guides/
GUIDE_PATH="$NOTES_DIR/lesson_${LESSON_ID_PADDED}.md"
if [[ ! -f "$GUIDE_PATH" ]]; then
  # Search study_guides/ for any file matching pattern
  FOUND=$(find "$STUDY_GUIDES_DIR" -maxdepth 1 -type f -name "*lesson*${LESSON_ID_PADDED}*.md" -o -name "*ep${LESSON_ID_PADDED}*.md" 2>/dev/null | head -n1 || true)
  if [[ -n "$FOUND" ]]; then
    GUIDE_PATH="$FOUND"
  else
    echo "ERROR: Study guide not found for lesson $LESSON_ID_PADDED"
    echo "Expected: $NOTES_DIR/lesson_${LESSON_ID_PADDED}.md"
    echo "       or study_guides/*ep${LESSON_ID_PADDED}*.md"
    exit 2
  fi
fi

# --- Launch GUI
echo "=========================================="
echo "Launching GUI Player for Lesson $LESSON_ID_PADDED"
echo "=========================================="
echo "Video: $VIDEO_PATH"
echo "Guide: $GUIDE_PATH"
echo "Autopause: ${AUTOPAUSE_FLAG:-disabled}"
echo "=========================================="
echo ""

exec python3 "$GUI_PLAYER" --video "$VIDEO_PATH" --guide "$GUIDE_PATH" $AUTOPAUSE_FLAG
