# Game Programming Episode 1 - Study Guide

## How to use this while watching

For each section:
1. Watch the segment (use the timestamps)
2. Pause
3. Do the watch tasks + recall questions (from memory)
4. (Optional) implement the checkpoint in your codebase

- Source captions: `transcripts/The_Cherno/Game_Programming_-_Episode_1_-_Resolution/captions.vtt`
- Block size: ~150 seconds

## Sections

### 1. [00:00:02 – 00:02:32]

**Likely topics:** Math basics

**Transcript excerpt:**

> hey what's up guys My Name Is AO and hey what's up guys My Name Is AO and welcome to the first episode of game welcome to the first episode of game welcome to the first episode of game programming so this is an entirely new programming so this is an entirely new programming so this is an entirely new series that I'm that I'm doing uh and series that I'm that I'm doing uh and series that I'm that I'm doing uh and basically the goal of this series is to basically the goal of this series is to…

**Watch tasks (do these right after watching):**
- Pause and restate the section in 1–2 sentences (no transcript).
- Identify 2 terms you'd need to implement this in code.
- Write one 'why' sentence: why does this matter for your engine/game?

**Recall questions (answer without looking):**
- What are the inputs and outputs described in this segment?
- What could go wrong if you implement this incorrectly?
- What would you measure/log to verify it works?

**Coding checkpoint (tie to your engine):**
- Add minimal logging around the concept discussed (start/end of frame, timing, etc.).
- Implement the smallest possible version (MVP) of the concept in your engine.
- Write a quick visual debug: draw a marker or overlay to prove it works.

---

### 2. [00:02:32 – 00:05:03]

**Likely topics:** Math basics

**Transcript excerpt:**

> going to sort of take things from the top so Java operates on a class based top so Java operates on a class based top so Java operates on a class based system like a file based system so in system like a file based system so in system like a file based system so in other words you have groups of code in other words you have groups of code in other words you have groups of code in separate files or or or as they're separate files or or or as they're separate files or or or as they're called in…

**Watch tasks (do these right after watching):**
- Pause and restate the section in 1–2 sentences (no transcript).
- Identify 2 terms you'd need to implement this in code.
- Write one 'why' sentence: why does this matter for your engine/game?

**Recall questions (answer without looking):**
- What are the inputs and outputs described in this segment?
- What could go wrong if you implement this incorrectly?
- What would you measure/log to verify it works?

**Coding checkpoint (tie to your engine):**
- Add minimal logging around the concept discussed (start/end of frame, timing, etc.).
- Implement the smallest possible version (MVP) of the concept in your engine.
- Write a quick visual debug: draw a marker or overlay to prove it works.

---

### 3. [00:05:03 – 00:07:33]

**Likely topics:** Render loop, Pixels & format

**Transcript excerpt:**

> um I want to go ahead and go to editors um I want to go ahead and go to editors and then text editors and hit show line and then text editors and hit show line and then text editors and hit show line numbers okay this is just a this is just numbers okay this is just a this is just numbers okay this is just a this is just a personal preference I do like seeing a personal preference I do like seeing a personal preference I do like seeing line numbers um it's great for debugging line numbers um…

**Watch tasks (do these right after watching):**
- Pause and restate the section in 1–2 sentences (no transcript).
- Identify 2 terms you'd need to implement this in code.
- Write one 'why' sentence: why does this matter for your engine/game?

**Recall questions (answer without looking):**
- Explain (from memory) the order: input → update → render → present. Where does dt come from?
- What are the inputs and outputs described in this segment?
- What could go wrong if you implement this incorrectly?
- What would you measure/log to verify it works?

**Coding checkpoint (tie to your engine):**
- Add a fixed-timestep update loop (e.g., 60 Hz) and render interpolation stub.
- Print/log pitch and pixel format; draw a test pattern (RGB bars) to validate packing.
- Add minimal logging around the concept discussed (start/end of frame, timing, etc.).
- Implement the smallest possible version (MVP) of the concept in your engine.

---

### 4. [00:07:33 – 00:10:05]

**Likely topics:** Render loop, Math basics

**Transcript excerpt:**

> the same so if we have multiple the same so if we have multiple instances of the game class width is instances of the game class width is instances of the game class width is always going to equal 300 it's not going always going to equal 300 it's not going always going to equal 300 it's not going to change now we won't have static in to change now we won't have static in to change now we won't have static in static references um we won't have static references um we won't have static references…

**Watch tasks (do these right after watching):**
- Pause and restate the section in 1–2 sentences (no transcript).
- Identify 2 terms you'd need to implement this in code.
- Write one 'why' sentence: why does this matter for your engine/game?

**Recall questions (answer without looking):**
- Explain (from memory) the order: input → update → render → present. Where does dt come from?
- What are the inputs and outputs described in this segment?
- What could go wrong if you implement this incorrectly?
- What would you measure/log to verify it works?

**Coding checkpoint (tie to your engine):**
- Add a fixed-timestep update loop (e.g., 60 Hz) and render interpolation stub.
- Add minimal logging around the concept discussed (start/end of frame, timing, etc.).
- Implement the smallest possible version (MVP) of the concept in your engine.
- Write a quick visual debug: draw a marker or overlay to prove it works.

---

### 5. [00:10:05 – 00:11:22]

**Likely topics:** Render loop, Pixels & format, Performance

**Transcript excerpt:**

> fairly fairly retro so essentially what fairly fairly retro so essentially what I've done here is I'm going to what I'm I've done here is I'm going to what I'm I've done here is I'm going to what I'm what I'm going to do in the future is what I'm going to do in the future is what I'm going to do in the future is scale up this width and height by three scale up this width and height by three scale up this width and height by three so I'm going to multiply the width and so I'm going to multiply…

**Watch tasks (do these right after watching):**
- Pause and restate the section in 1–2 sentences (no transcript).
- Identify 2 terms you'd need to implement this in code.
- Write one 'why' sentence: why does this matter for your engine/game?

**Recall questions (answer without looking):**
- Name 2 likely bottlenecks here and one measurement you'd add to confirm them.
- Explain (from memory) the order: input → update → render → present. Where does dt come from?
- What are the inputs and outputs described in this segment?
- What could go wrong if you implement this incorrectly?

**Coding checkpoint (tie to your engine):**
- Add a fixed-timestep update loop (e.g., 60 Hz) and render interpolation stub.
- Print/log pitch and pixel format; draw a test pattern (RGB bars) to validate packing.
- Add minimal logging around the concept discussed (start/end of frame, timing, etc.).
- Implement the smallest possible version (MVP) of the concept in your engine.

---

## End-of-video reinforcement

Write this from memory (no transcript):
- 5-bullet summary of the lesson
- 3 terms you can now define precisely
- 1 thing you will implement next session
