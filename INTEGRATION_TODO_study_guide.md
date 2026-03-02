# Integration TODO: Study Guide Generator

## Overview
Integrate `make_study_guide.py` into the transcript workflow so users can:
1. Download video captions + metadata → ytdl_transcripts.py
2. Convert captions to structured study guide → make_study_guide.py

## Critical Requirements (Golden Rule)
⚠️ **Always use `.vtt` files (not plain `.txt` transcripts) because timestamps are essential.**
- Study guide only works with VTT files that have `HH:MM:SS.mmm --> HH:MM:SS.mmm` timing data
- Plain text transcripts lose all temporal information
- Ensure ytdl_transcripts.py always saves `.vtt` files (currently does ✓)
- If user only has transcript.txt, regenerate captions as .vtt via yt-dlp

## Tasks to Implement

### 1. Add optional study guide generation to ytdl_transcripts.py
   - [ ] Add `--make-study-guide` flag (boolean, default: False)
   - [ ] Add `--study-guide-block-seconds` flag (default: 150)
   - [ ] After completing each transcript download, optionally invoke make_study_guide.py
   - [ ] Output study guides to `study_guides/<channel>/<video>/study_guide.md`
   - [ ] Print guide path to stdout on success
   - ** Example usage:**
       ```bash
       python3 tools/ytdl_transcripts.py --lang en \
         --make-study-guide \
         --study-guide-block-seconds 120 \
         "https://youtube.com/watch?v=VIDEO_ID"
       ```

### 2. Create convenience wrapper script: `tools/download_and_study.sh`
   - [ ] Takes: URL, optional language, optional block-seconds
   - [ ] Calls: ytdl_transcripts.py → then make_study_guide.py
   - [ ] Usage: `./tools/download_and_study.sh "https://youtube.com/watch?v=VIDEO_ID"`
   - [ ] Output structure clearly documented

### 3. Document the full workflow
   - [ ] Update README_transcripts.md with:
     - When to use study guides (learning/engine dev)
     - Full command examples (separate + integrated)
     - Where outputs go (transcripts/ + study_guides/)
     - How to view guides (markdown preview, side-by-side with video)
   - [ ] Add section: "Workflow: From Raw Video to Study Guide"

### 4. Add validation: .vtt presence check
   - [ ] In make_study_guide.py: improve error message if .vtt missing
   - [ ] In ytdl_transcripts.py: ensure .vtt is always created or warn user
   - [ ] Add helper: `tools/find_missing_vtt.py` (optional, lists transcripts without .vtt)

### 5. Add keyword customization (future)
   - [ ] Allow user to pass custom keywords file: `--keywords-json custom_topics.json`
   - [ ] Extend GRAPHICS_KEYWORDS for other domains (ML, web, game design, etc.)
   - [ ] Make it easy to swap keyword sets by topic

### 6. Add study guide output format options (future)
   - [ ] Support `--guide-format [markdown|html|pdf]` (currently markdown only)
   - [ ] Consider: HTML with clickable timestamps linking to YouTube

---

## Implementation Priority

**Phase 1 (Immediate):**
- ✅ Create tools/make_study_guide.py (DONE)
- ✅ Create tools/study_guide_templates.py (DONE)
- ✅ Test with existing .vtt files (DONE)
- [ ] Task #2: Wrapper script
- [ ] Task #3: Documentation

**Phase 2 (Soon):**
- [ ] Task #1: Integration into ytdl_transcripts.py
- [ ] Task #4: Validation checks

**Phase 3 (Nice-to-have):**
- [ ] Task #5: Customizable keywords
- [ ] Task #6: Format options

---

## Testing Checklist

- [ ] `make_study_guide.py` works with valid .vtt (DONE ✓)
- [ ] Produces markdown with timestamps, topics, questions, checkpoints
- [ ] Test with multiple videos (different durations)
- [ ] Test edge cases: very short video (<2 min), very long (>2 hours)
- [ ] Verify timestamps are clickable/correct
- [ ] Test block-seconds variations (60, 120, 150, 240)

---

## Why This Matters

Without integration, users must:
```bash
# Current: Manual 2-step process
python3 tools/ytdl_transcripts.py --lang en "URL"
python3 tools/make_study_guide.py transcripts/<path>/captions.vtt -o study_guides/<custom_path>.md
```

After integration:
```bash
# After Task #1: Seamless one-step
python3 tools/ytdl_transcripts.py --lang en --make-study-guide --study-guide-block-seconds 150 "URL"

# After Task #2: Even simpler (shell wrapper)
./tools/download_and_study.sh "URL"
```

---

## Notes
- Study guide is optional; transcript Download works fine without it
- Always prioritize .vtt availability; study guide gracefully skips if .vtt missing
- Keep block timing (150s default ≈ 2.5 min) human-friendly for side-by-side video watching
