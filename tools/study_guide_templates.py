# tools/study_guide_templates.py
from __future__ import annotations

GRAPHICS_KEYWORDS = {
    # topic -> keywords (very lightweight heuristic)
    "Render loop": ["render loop", "frame", "fps", "delta time", "dt", "update", "fixed timestep", "vsync"],
    "Framebuffer": ["framebuffer", "backbuffer", "front buffer", "swap", "present", "double buffer"],
    "Pixels & format": ["pixel", "argb", "rgba", "rgb", "pitch", "stride", "bit", "color"],
    "Blending & alpha": ["alpha", "blend", "additive", "premultiplied", "opacity", "composite"],
    "Math basics": ["vector", "matrix", "dot", "normalize", "lerp", "sin", "cos"],
    "Textures & sprites": ["texture", "sprite", "quad", "uv", "sampling", "filter"],
    "Particles": ["particle", "emitter", "spawn", "lifetime", "velocity"],
    "Performance": ["optimize", "performance", "profil", "cpu", "cache", "branch", "alloc", "malloc"],
    "Input & events": ["input", "keyboard", "mouse", "event", "poll", "handle"],
}

DEFAULT_WATCH_TASKS = [
    "Pause and restate the section in 1–2 sentences (no transcript).",
    "Identify 2 terms you'd need to implement this in code.",
    "Write one 'why' sentence: why does this matter for your engine/game?",
]

DEFAULT_RECALL_QUESTIONS = [
    "What are the inputs and outputs described in this segment?",
    "What could go wrong if you implement this incorrectly?",
    "What would you measure/log to verify it works?",
]

DEFAULT_CODING_CHECKPOINTS = [
    "Add minimal logging around the concept discussed (start/end of frame, timing, etc.).",
    "Implement the smallest possible version (MVP) of the concept in your engine.",
    "Write a quick visual debug: draw a marker or overlay to prove it works.",
]
