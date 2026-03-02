# TODO: Processed Video Workflow Implementation

## Overview
Transform each YouTube lesson into a **single local video file** with embedded captions, chapters, and optional auto-pause at segment boundaries, enabling distraction-free studying in one window (mpv).

---

## Critical Dependencies (MUST INSTALL FIRST)

### System Requirements
- [ ] Verify OS: Ubuntu/Debian-based Linux (required for mpv + ffmpeg ecosystem)
- [ ] Install yt-dlp: `sudo apt update && sudo apt install -y yt-dlp`
- [ ] Install ffmpeg: `sudo apt install -y ffmpeg`
- [ ] Install mpv: `sudo apt install -y mpv`
- [ ] Verify Python 3: `python3 --version` (should be 3.7+)

### Verification Commands
```bash
# Run these to confirm all dependencies are met:
yt-dlp --version      # Should show version
ffmpeg -version       # Should show version
mpv --version         # Should show version
python3 --version     # Should show 3.x
```

**BLOCKER:** Do not proceed until all 4 commands succeed.

---

## Files Created (Phase 1 - Core Tools)

### ✅ COMPLETED
1. [x] `tools/guide_to_chapters.py` — Converts study guide markdown to FFmpeg chapter metadata
2. [x] `tools/process_lesson.sh` — Orchestrates full workflow (download → guide → chapters → mux)
3. [x] `tools/mpv_autopause_chapters.lua` — Optional mpv script for auto-pause at chapter boundaries

### Permissions
- [ ] Make executable: `chmod +x tools/guide_to_chapters.py tools/process_lesson.sh`

---

## Implementation Phases

### Phase 1: Core Tooling Setup ✅ (CURRENT)
- [x] Create guide_to_chapters.py
- [x] Create process_lesson.sh
- [x] Create mpv_autopause_chapters.lua
- [ ] Set file permissions
- [ ] Test guide_to_chapters.py with existing study guide
- [ ] Test process_lesson.sh with one test video
- [ ] Test mpv playback with chapters

### Phase 2: Integration Testing
- [ ] Create test directory structure: `course/{raw,notes,processed}/`
- [ ] Run full workflow on 1 test video (short, <5 min recommended)
- [ ] Verify outputs:
  - [ ] `course/raw/lesson_01.*` exists (video file)
  - [ ] `course/notes/lesson_01.md` exists (study guide with timestamps)
  - [ ] `course/processed/lesson_01.mkv` exists (final video)
  - [ ] `course/processed/lesson_01.ffmeta` exists (chapter metadata)
- [ ] Test mpv playback: `mpv course/processed/lesson_01.mkv`
  - [ ] Video plays smoothly
  - [ ] Subtitles are available (press 's' to toggle)
  - [ ] Chapters are present (check with 'PGUP'/'PGDN' keys)
- [ ] Test auto-pause: `mpv --script=tools/mpv_autopause_chapters.lua course/processed/lesson_01.mkv`
  - [ ] Video pauses at each chapter boundary
  - [ ] Message shows "Paused: end of segment X"
  - [ ] Spacebar resumes playback
  - [ ] Shift+P toggles auto-pause on/off

### Phase 3: Production Batch Processing
- [ ] Process all course videos (use existing playlist or manual list)
- [ ] For each lesson URL:
  ```bash
  tools/process_lesson.sh <NUM> "<URL>" en
  ```
- [ ] Verify all outputs for completeness
- [ ] Organize course/ directory structure
- [ ] Archive raw files (optional, can delete to save space)

### Phase 4: Documentation & Workflow
- [ ] Update README_transcripts.md with processed video workflow
- [ ] Document mpv keybindings:
  - [ ] Spacebar: Play/Pause
  - [ ] PGUP/PGDN: Previous/Next chapter
  - [ ] 's': Toggle subtitles
  - [ ] Shift+P: Toggle auto-pause (when using Lua script)
  - [ ] 'q': Quit
- [ ] Create quick-reference cheat sheet: `PLAYBACK_GUIDE.md`
- [ ] Add workflow diagrams (optional)

### Phase 5: Advanced Features (Future)
- [ ] Extend mpv Lua script to show study guide prompts on-screen
  - [ ] Load `course/notes/lesson_XX.md` automatically
  - [ ] Display "Watch tasks" as overlay at each pause
  - [ ] Display "Recall questions" as overlay
  - [ ] Add keybinding to cycle through questions
- [ ] Add support for multiple subtitle tracks (e.g., en + translated)
- [ ] Implement bookmark/notes-taking in mpv via Lua script
- [ ] Create mpv config preset for study mode: `~/.config/mpv/study.conf`

---

## Testing Checklist (STRICT)

### Test 1: guide_to_chapters.py
```bash
# Prerequisites: Must have existing study guide with timestamp headers
python3 tools/guide_to_chapters.py \
  study_guides/game_prog_ep01_study_guide.md \
  -o test_chapters.ffmeta

# Expected output: "Wrote chapters: test_chapters.ffmeta (N segments)"
# Verify file format:
head -20 test_chapters.ffmeta
# Should show: ;FFMETADATA1 followed by [CHAPTER] blocks
```

**Pass Criteria:**
- [x] Script runs without errors
- [ ] Output file created
- [ ] File contains valid FFmpeg metadata format
- [ ] Chapter count matches sections in markdown
- [ ] START/END times are in milliseconds
- [ ] Chapter titles match "Segment N" format

### Test 2: process_lesson.sh (End-to-End)
```bash
# Use a SHORT test video (1-3 minutes) to save time/bandwidth
# Example: any tutorial or lecture video from YouTube
tools/process_lesson.sh 99 "https://youtube.com/watch?v=TEST_VIDEO_ID" en
```

**Pass Criteria:**
- [ ] Script completes without fatal errors
- [ ] `course/raw/lesson_99.*` video file exists (check size > 0)
- [ ] `course/raw/lesson_99.*.vtt` captions file exists
- [ ] `course/notes/lesson_99.md` study guide created
- [ ] Study guide contains timestamped sections (### N. [HH:MM:SS – HH:MM:SS])
- [ ] `course/processed/lesson_99.ffmeta` chapter file exists
- [ ] `course/processed/lesson_99.mkv` final video exists
- [ ] MKV file size is reasonable (similar to original video size)

### Test 3: mpv Playback (Manual Verification)
```bash
mpv course/processed/lesson_99.mkv
```

**Pass Criteria:**
- [ ] Video plays without stuttering
- [ ] Audio is synchronized
- [ ] Press 's' → subtitles appear/disappear correctly
- [ ] Subtitle text matches video content
- [ ] Press PGUP → jumps to previous chapter (if multiple chapters exist)
- [ ] Press PGDN → jumps to next chapter
- [ ] Chapter names appear in mpv OSD ("Segment 1", "Segment 2", etc.)

### Test 4: Auto-Pause Feature
```bash
mpv --script=tools/mpv_autopause_chapters.lua course/processed/lesson_99.mkv
```

**Pass Criteria:**
- [ ] Video starts playing normally
- [ ] Video auto-pauses at first chapter boundary
- [ ] OSD message displays "Paused: end of segment 1"
- [ ] Spacebar resumes playback
- [ ] Video auto-pauses at next chapter boundary
- [ ] Press Shift+P → message shows "Auto-pause chapters: OFF"
- [ ] Video no longer auto-pauses after disabling
- [ ] Press Shift+P again → message shows "Auto-pause chapters: ON"
- [ ] Feature re-enables correctly

---

## Error Handling & Edge Cases

### Case 1: No Captions Available
**Scenario:** YouTube video has no captions (human or auto-generated)
**Expected Behavior:**
- [ ] Script continues (does not crash)
- [ ] Warning message: "No VTT captions found..."
- [ ] Guide fallback: Minimal placeholder created
- [ ] Final MKV: Video-only (no subtitle track)
**Test:** Find a video without captions and run workflow

### Case 2: Very Short Video (<2 minutes)
**Scenario:** Video shorter than block-seconds (150s)
**Expected Behavior:**
- [ ] Single section/chapter created
- [ ] Timestamps cover 00:00:00 to video end
- [ ] No errors or crashes
**Test:** Process a 1-minute video

### Case 3: Very Long Video (>2 hours)
**Scenario:** Long lecture/course video
**Expected Behavior:**
- [ ] Multiple chapters created (every ~150 seconds)
- [ ] All chapters accessible in mpv
- [ ] No memory issues or timeouts
- [ ] Large file size is acceptable
**Test:** Process a 2+ hour video (optional, time-intensive)

### Case 4: Playlist URL Instead of Single Video
**Scenario:** User passes playlist URL to process_lesson.sh
**Expected Behavior:**
- [ ] yt-dlp should download only first video in playlist (default behavior)
- [ ] OR: Script rejects playlist URLs with clear error message
**Decision Required:** Should we support batch processing playlists?
**Recommended:** Add `--no-playlist` to yt-dlp commands in process_lesson.sh

### Case 5: Non-YouTube URL (Vimeo, etc.)
**Scenario:** User tries to process non-YouTube video
**Expected Behavior:**
- [ ] yt-dlp supports hundreds of sites (should work)
- [ ] If site unsupported: yt-dlp error message
- [ ] Script fails gracefully
**Test:** Try a Vimeo or other platform URL

---

## Known Limitations & Future Work

### Current Limitations
1. **Audio-only content:** Process works but produces video-less MKV (acceptable)
2. **Multiple audio tracks:** Only primary audio track embedded
3. **Multiple subtitle languages:** Only single language processed (lang parameter)
4. **Chapter naming:** Generic "Segment N" (no intelligent topic extraction)
5. **mpv only:** Playback workflow assumes Linux + mpv (not cross-platform)

### Enhancement Ideas (Backlog)
- [ ] Cross-platform: Add VLC/Windows Media Player instructions
- [ ] Multi-language subs: Support `--langs en,es,fr` to embed all
- [ ] Intelligent chapter titles: Extract topic keywords from guide
- [ ] Resume from last position: mpv config or script to save/restore playback state
- [ ] Study timer: Log actual study time per lesson
- [ ] Spaced repetition: Schedule re-watch dates for each lesson
- [ ] Export to Anki: Convert recall questions to flashcards

---

## Directory Structure (Expected Output)

After processing multiple lessons, structure looks like:

```
the_cherno/
├── tools/
│   ├── guide_to_chapters.py
│   ├── process_lesson.sh
│   ├── mpv_autopause_chapters.lua
│   ├── make_study_guide.py
│   └── study_guide_templates.py
├── course/
│   ├── raw/                       # Intermediate files (can archive/delete)
│   │   ├── lesson_01.webm
│   │   ├── lesson_01.en.vtt
│   │   ├── lesson_02.mp4
│   │   └── lesson_02.en.vtt
│   ├── notes/                     # Study guides (keep)
│   │   ├── lesson_01.md
│   │   └── lesson_02.md
│   └── processed/                 # Final playable videos (keep)
│       ├── lesson_01.mkv
│       ├── lesson_01.ffmeta
│       ├── lesson_02.mkv
│       └── lesson_02.ffmeta
├── transcripts/                   # Old workflow (can keep or migrate)
└── study_guides/                  # Old workflow (can keep or migrate)
```

**Space Management:**
- Raw files (`course/raw/`) can be deleted after MKV creation
- Processed MKVs (`course/processed/`) are final output (keep)
- Notes (`course/notes/`) are small text files (always keep)

---

## Integration with Existing Tools

### Relationship to Existing Workflow
**Old Workflow (Still Valid):**
```bash
# Download transcript only
python3 tools/ytdl_transcripts.py --lang en "URL"
# Generate study guide
python3 tools/make_study_guide.py transcripts/.../captions.vtt -o guide.md
```

**New Workflow (Processed Video):**
```bash
# All-in-one: video + embedded captions + chapters + guide
tools/process_lesson.sh 01 "URL" en
```

**When to Use Each:**
- **Old workflow:** Prefer text-based study, browser playback, lightweight (no video files)
- **New workflow:** Prefer local playback, distraction-free, chapter navigation, auto-pause enforcement

**Coexistence:**
- Both workflows can run on same videos
- Outputs stored in different directories (no conflicts)
- Users can choose per video based on study style

---

## Troubleshooting Guide

### Issue: "Missing: yt-dlp" error
**Solution:** Install yt-dlp: `sudo apt install -y yt-dlp`

### Issue: "Missing: ffmpeg" error
**Solution:** Install ffmpeg: `sudo apt install -y ffmpeg`

### Issue: "Missing: mpv" error
**Solution:** Install mpv: `sudo apt install -y mpv`

### Issue: No chapters appear in mpv
**Diagnosis:**
1. Check if `course/processed/lesson_XX.ffmeta` exists and has content
2. Check if study guide has timestamp headers: `### N. [HH:MM:SS – HH:MM:SS]`
3. Verify FFmpeg mux command succeeded (check script output)
**Solution:** Re-run process_lesson.sh with verbose ffmpeg output

### Issue: Subtitles not showing in mpv
**Diagnosis:**
1. Check if VTT file was downloaded: `ls course/raw/lesson_XX*.vtt`
2. Press 's' in mpv to toggle subtitles
3. Press 'v' in mpv to cycle subtitle tracks
**Solution:** Re-download with explicit subtitle format

### Issue: Video stuttering in mpv
**Diagnosis:** Hardware/codec issue
**Solution:** Try software decoding: `mpv --vo=gpu --hwdec=no course/processed/lesson_XX.mkv`

### Issue: Auto-pause not working
**Diagnosis:**
1. Verify Lua script loaded: mpv should show no errors on startup
2. Check if chapters exist: press PGUP/PGDN to navigate
3. Verify script path: `mpv --script=/full/path/to/tools/mpv_autopause_chapters.lua ...`
**Solution:** Use absolute path or copy script to `~/.config/mpv/scripts/`

---

## Success Metrics (How to Know It Works)

### Definition of Done (Per Lesson)
✅ A lesson is "successfully processed" when:
1. Final MKV plays smoothly in mpv
2. Subtitles are present and accurate
3. Chapters are navigable with PGUP/PGDN
4. Auto-pause script works at chapter boundaries
5. Study guide has timestamped sections matching chapters
6. All outputs are in correct directories

### Batch Processing Success
✅ Full course is "ready to study" when:
1. All N lessons processed without errors
2. All `course/processed/lesson_*.mkv` files exist
3. All `course/notes/lesson_*.md` files exist
4. Total course duration matches sum of all video lengths
5. Playback order tested (lesson 01 → 02 → 03 → ...)

---

## Next Steps (Immediate Actions)

1. **[ ] VERIFY DEPENDENCIES** — Run all 4 verification commands
2. **[ ] SET PERMISSIONS** — `chmod +x tools/guide_to_chapters.py tools/process_lesson.sh`
3. **[ ] TEST CHAPTER CONVERSION** — Run guide_to_chapters.py on existing study guide
4. **[ ] PROCESS ONE TEST VIDEO** — Run process_lesson.sh with short test video
5. **[ ] MANUAL PLAYBACK TEST** — Open MKV in mpv and verify all features
6. **[ ] DOCUMENT WORKFLOW** — Update README with new process
7. **[ ] BATCH PROCESS COURSE** — Run on all intended videos

**BLOCKER RESOLUTION ORDER:**
- Cannot test without dependencies installed (Step 1)
- Cannot run without execute permissions (Step 2)
- Cannot validate without test run (Steps 3-5)
- Cannot use in production without documentation (Step 6)

---

## Maintenance & Long-Term Considerations

### Regular Updates Needed
- [ ] yt-dlp: Update monthly (`sudo apt update && sudo apt upgrade yt-dlp`)
- [ ] ffmpeg: Update with OS security patches
- [ ] mpv: Update with OS patches

### Backup Strategy
- [ ] `course/processed/*.mkv` — Primary backup target (large files)
- [ ] `course/notes/*.md` — Secondary backup (small, critical)
- [ ] `course/raw/` — Optional (can re-download if needed)

### Archival
- [ ] After completing course, archive entire `course/` directory
- [ ] Compress old courses: `tar -czf course_archive_YYYY-MM.tar.gz course/`
- [ ] Store on external drive or cloud storage

---

## Review & Sign-Off

**Before considering this TODO complete, verify:**
- [ ] All Phase 1 tasks done
- [ ] All Phase 2 tests pass
- [ ] At least 3 videos processed successfully in production
- [ ] Workflow documented in main README
- [ ] Known issues/limitations documented
- [ ] Team/user trained on new workflow (if applicable)

**TODO Complete When:**
- All checkboxes above are marked [x]
- User can independently process new videos using documented workflow
- No critical bugs remain unresolved
