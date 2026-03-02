#!/usr/bin/env bash
set -euo pipefail

TSV_PATH="${1:-}"
LANG="${2:-en}"

if [[ -z "$TSV_PATH" ]]; then
  echo "Usage: $0 <queue_tsv> [lang]"
  echo "Example: $0 course/videos/lesson_urls.tsv en"
  exit 1
fi

if [[ ! -f "$TSV_PATH" ]]; then
  echo "ERROR: queue file not found: $TSV_PATH"
  exit 2
fi

if [[ ! -x "tools/process_lesson.sh" ]]; then
  echo "ERROR: tools/process_lesson.sh is missing or not executable"
  echo "Fix: chmod +x tools/process_lesson.sh"
  exit 2
fi

processed_count=0
failed_count=0

while IFS=$'\t' read -r index url title uploader || [[ -n "${index:-}" || -n "${url:-}" ]]; do
  if [[ -z "${index:-}" || -z "${url:-}" ]]; then
    continue
  fi

  if [[ "${index:0:1}" == "#" ]]; then
    continue
  fi

  if [[ ! "$index" =~ ^[0-9]+$ ]]; then
    continue
  fi

  lesson_num=$(printf "%02d" "$index")

  echo "=========================================="
  echo "Processing lesson ${lesson_num}"
  echo "URL: $url"
  if [[ -n "${title:-}" ]]; then
    echo "Title: $title"
  fi
  if [[ -n "${uploader:-}" ]]; then
    echo "Uploader: $uploader"
  fi
  echo "=========================================="

  if tools/process_lesson.sh "$lesson_num" "$url" "$LANG"; then
    processed_count=$((processed_count + 1))
  else
    echo "ERROR: lesson ${lesson_num} failed"
    failed_count=$((failed_count + 1))
  fi

done < "$TSV_PATH"

echo "=========================================="
echo "Playlist processing complete"
echo "Succeeded: $processed_count"
echo "Failed:    $failed_count"
echo "=========================================="

if [[ "$failed_count" -gt 0 ]]; then
  exit 3
fi
