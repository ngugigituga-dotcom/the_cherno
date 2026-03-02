#!/usr/bin/env python3
# tools/make_study_guide.py
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

# Add parent directory to path so we can import study_guide_templates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from study_guide_templates import (
    GRAPHICS_KEYWORDS,
    DEFAULT_WATCH_TASKS,
    DEFAULT_RECALL_QUESTIONS,
    DEFAULT_CODING_CHECKPOINTS,
)

# ----------------------------
# VTT parsing
# ----------------------------

TS_LINE_RE = re.compile(
    r"^(?P<t0>\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})\s*-->\s*"
    r"(?P<t1>\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})"
)

TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")


def ts_to_seconds(ts: str) -> float:
    # supports "HH:MM:SS.mmm" or "MM:SS.mmm"
    if ts.count(":") == 2:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0
    mm, rest = ts.split(":")
    ss, ms = rest.split(".")
    return int(mm) * 60 + int(ss) + int(ms) / 1000.0


def seconds_to_hhmmss(seconds: float) -> str:
    s = int(seconds + 0.5)
    hh = s // 3600
    mm = (s % 3600) // 60
    ss = s % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def clean_text(s: str) -> str:
    s = s.replace("\r", "")
    s = TAG_RE.sub("", s)
    s = s.replace("&nbsp;", " ")
    s = WHITESPACE_RE.sub(" ", s).strip()
    return s


@dataclass
class Cue:
    t0: float
    t1: float
    text: str


def parse_vtt(path: str) -> List[Cue]:
    cues: List[Cue] = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [ln.rstrip("\n") for ln in f]

    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        m = TS_LINE_RE.match(ln)
        if not m:
            i += 1
            continue

        t0 = ts_to_seconds(m.group("t0"))
        t1 = ts_to_seconds(m.group("t1"))

        # Collect following text lines until blank
        i += 1
        text_lines = []
        while i < len(lines) and lines[i].strip() != "":
            # skip styling-ish lines
            if lines[i].startswith("NOTE") or lines[i].startswith("STYLE") or lines[i].startswith("REGION"):
                i += 1
                continue
            text_lines.append(lines[i])
            i += 1

        text = clean_text(" ".join(text_lines))
        if text:
            cues.append(Cue(t0=t0, t1=t1, text=text))
        i += 1

    # Merge consecutive identical lines (common in auto-subs)
    merged: List[Cue] = []
    for c in cues:
        if merged and merged[-1].text == c.text and abs(merged[-1].t1 - c.t0) < 1.0:
            merged[-1].t1 = c.t1
        else:
            merged.append(c)
    return merged


# ----------------------------
# Chunking and topic extraction
# ----------------------------

@dataclass
class Block:
    t0: float
    t1: float
    text: str
    topics: List[str]


def infer_topics(text: str) -> List[str]:
    t = text.lower()
    hits = []
    for topic, keys in GRAPHICS_KEYWORDS.items():
        if any(k in t for k in keys):
            hits.append(topic)
    # cap to keep it readable
    return hits[:3]


def build_blocks(cues: List[Cue], block_seconds: int) -> List[Block]:
    if not cues:
        return []

    blocks: List[Block] = []
    cur_t0 = cues[0].t0
    cur_t1 = cues[0].t1
    buf: List[str] = []

    def flush():
        nonlocal cur_t0, cur_t1, buf
        text = clean_text(" ".join(buf))
        if text:
            blocks.append(Block(t0=cur_t0, t1=cur_t1, text=text, topics=infer_topics(text)))
        buf = []

    window_start = cur_t0
    window_end = window_start + block_seconds

    for c in cues:
        # start new block if cue begins beyond current window
        if c.t0 >= window_end and buf:
            flush()
            window_start = c.t0
            window_end = window_start + block_seconds
            cur_t0 = c.t0

        cur_t1 = max(cur_t1, c.t1)
        buf.append(c.text)

    flush()
    return blocks


# ----------------------------
# Guide generation
# ----------------------------

def make_section_questions(topics: List[str]) -> Tuple[List[str], List[str]]:
    # slightly customize based on inferred topics (simple, deterministic)
    watch = list(DEFAULT_WATCH_TASKS)
    recall = list(DEFAULT_RECALL_QUESTIONS)

    if "Render loop" in topics:
        recall.insert(0, "Explain (from memory) the order: input → update → render → present. Where does dt come from?")
    if "Framebuffer" in topics:
        recall.insert(0, "What is a framebuffer in memory terms (layout, pitch/stride), and why clear it each frame?")
    if "Blending & alpha" in topics:
        recall.insert(0, "Describe additive vs alpha blending. When would you choose each in a 2D engine?")
    if "Performance" in topics:
        recall.insert(0, "Name 2 likely bottlenecks here and one measurement you'd add to confirm them.")

    # cap to keep sections short
    return watch[:3], recall[:4]


def make_coding_checkpoints(topics: List[str]) -> List[str]:
    checks = list(DEFAULT_CODING_CHECKPOINTS)

    if "Framebuffer" in topics:
        checks.insert(0, "Implement clear(color) and verify by alternating colors each frame.")
    if "Pixels & format" in topics:
        checks.insert(0, "Print/log pitch and pixel format; draw a test pattern (RGB bars) to validate packing.")
    if "Blending & alpha" in topics:
        checks.insert(0, "Add additive blending in software for a sprite/light and demonstrate a glow effect.")
    if "Render loop" in topics:
        checks.insert(0, "Add a fixed-timestep update loop (e.g., 60 Hz) and render interpolation stub.")

    return checks[:4]


def write_markdown(
    out_path: str,
    title: str,
    source: str,
    blocks: List[Block],
    block_seconds: int,
) -> None:
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("## How to use this while watching\n\n")
        f.write("For each section:\n")
        f.write("1. Watch the segment (use the timestamps)\n")
        f.write("2. Pause\n")
        f.write("3. Do the watch tasks + recall questions (from memory)\n")
        f.write("4. (Optional) implement the checkpoint in your codebase\n\n")
        f.write(f"- Source captions: `{source}`\n")
        f.write(f"- Block size: ~{block_seconds} seconds\n\n")

        f.write("## Sections\n\n")

        for idx, b in enumerate(blocks, start=1):
            t0 = seconds_to_hhmmss(b.t0)
            t1 = seconds_to_hhmmss(b.t1)
            topics = b.topics or ["(no strong topic detected)"]

            f.write(f"### {idx}. [{t0} – {t1}]\n\n")
            f.write(f"**Likely topics:** {', '.join(topics)}\n\n")

            # transcript excerpt (short)
            excerpt = b.text
            if len(excerpt) > 500:
                excerpt = excerpt[:500].rsplit(" ", 1)[0] + "…"
            f.write("**Transcript excerpt:**\n\n")
            f.write(f"> {excerpt}\n\n")

            watch_tasks, recall_qs = make_section_questions(topics)
            coding = make_coding_checkpoints(topics)

            f.write("**Watch tasks (do these right after watching):**\n")
            for t in watch_tasks:
                f.write(f"- {t}\n")
            f.write("\n")

            f.write("**Recall questions (answer without looking):**\n")
            for q in recall_qs:
                f.write(f"- {q}\n")
            f.write("\n")

            f.write("**Coding checkpoint (tie to your engine):**\n")
            for c in coding:
                f.write(f"- {c}\n")
            f.write("\n---\n\n")

        f.write("## End-of-video reinforcement\n\n")
        f.write("Write this from memory (no transcript):\n")
        f.write("- 5-bullet summary of the lesson\n")
        f.write("- 3 terms you can now define precisely\n")
        f.write("- 1 thing you will implement next session\n")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Convert YouTube VTT captions into a structured study guide Markdown."
    )
    ap.add_argument("vtt", help="Path to captions .vtt file (recommended; contains timestamps).")
    ap.add_argument(
        "-o", "--out",
        default="video_01_study_guide.md",
        help="Output markdown path."
    )
    ap.add_argument(
        "--title",
        default="Video Study Guide",
        help="Title to put in the markdown."
    )
    ap.add_argument(
        "--block-seconds",
        type=int,
        default=150,
        help="Approx seconds per section (e.g., 120–240)."
    )

    args = ap.parse_args()

    vtt_path = args.vtt
    if not os.path.exists(vtt_path):
        print(f"ERROR: VTT file not found: {vtt_path}", file=sys.stderr)
        return 2

    cues = parse_vtt(vtt_path)
    if not cues:
        print(f"ERROR: No cues parsed from {vtt_path}. Is it a valid .vtt?", file=sys.stderr)
        return 2

    blocks = build_blocks(cues, args.block_seconds)
    write_markdown(args.out, args.title, args.vtt, blocks, args.block_seconds)

    print(f"Wrote: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
