# gui_player/checkpoint_templates.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

@dataclass
class CheckpointContext:
    lesson_id: str  # e.g. "01"
    video_path: str
    guide_path: str

def default_checkpoint_template(ctx: CheckpointContext) -> str:
    return f"""# Lesson {ctx.lesson_id} checkpoint

## Source
- Video: {ctx.video_path}
- Guide: {ctx.guide_path}

## What I learned (5 bullets)
- 
- 
- 
- 
- 

## Segment notes (optional)
> Add short notes per segment as you go.

## What I implemented (links/notes)
- File(s) changed:
  - 
- What changed:
  - 
- Result:
  - 

## Next lesson target
- The 1 feature I will implement after Lesson {int(ctx.lesson_id) + 1:02d}:
  - 
"""

def segment_block(lesson_id: str, seg_index: int, t0_hms: str, t1_hms: str, topics: str) -> str:
    topics_line = topics.strip()
    if not topics_line:
        topics_line = "(no strong topic detected)"

    return f"""## Segment {seg_index:02d} ({t0_hms} – {t1_hms})
- Topics: {topics_line}
- Recall answers:
  - 
  - 
- Code checkpoint done:
  - 
- Notes:
  - 

"""
