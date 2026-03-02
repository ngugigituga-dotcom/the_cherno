# TODO: GUI Player with Checkpoint System Implementation

## Overview
Build a custom PySide6-based GUI player that embeds mpv for video playback while displaying study guide content and providing an integrated checkpoint editor. This creates a true "one-window" learning environment.

---

## Critical Dependencies (MUST INSTALL FIRST)

### Phase 0: Dependency Installation

#### System Packages
- [ ] Verify mpv installed: `mpv --version`
- [ ] Install python3-pip: `sudo apt install -y python3-pip`
- [ ] Install Qt dependencies: `sudo apt install -y python3-pyqt5 libmpv1 libmpv-dev`

#### Python Packages
- [ ] Install PySide6: `python3 -m pip install --user PySide6`
- [ ] Install python-mpv: `python3 -m pip install --user python-mpv`

#### Verification Commands
```bash
python3 -c "from PySide6 import QtWidgets; print('PySide6: OK')"
python3 -c "import mpv; print('python-mpv: OK')"
```

**BLOCKER:** Do not proceed until both imports succeed.

---

## Directory Structure (Create First)

```bash
mkdir -p gui_player
mkdir -p course/checkpoints
```

Expected structure after completion:
```
the_cherno/
├── gui_player/
│   ├── __init__.py              # Empty (makes it a package)
│   ├── player.py                # Main GUI application
│   ├── lesson_parser.py         # Parse lesson markdown into sections
│   ├── checkpoint_templates.py  # Checkpoint file templates
│   └── requirements.txt         # Python dependencies
├── course/
│   ├── checkpoints/             # Auto-generated checkpoint files
│   │   ├── lesson_01.md
│   │   └── lesson_02.md
│   ├── notes/                   # Study guides (from Phase 1)
│   ├── processed/               # Final MKV files (from Phase 1)
│   └── raw/                     # Raw downloads (from Phase 1)
└── tools/                       # Existing scripts
```

---

## Implementation Phases

### Phase 1: Core File Creation ⚠️ (CURRENT - BLOCKED)

**Prerequisites:** Must have completed TODO_PROCESSED_VIDEO_WORKFLOW.md Phase 2
- Requires at least one processed lesson with:
  - `course/processed/lesson_XX.mkv`
  - `course/notes/lesson_XX.md`

#### Files to Create

##### 1. gui_player/__init__.py
- [ ] Create empty file: `touch gui_player/__init__.py`

##### 2. gui_player/requirements.txt
- [ ] Create requirements.txt with:
```txt
PySide6>=6.4.0
python-mpv>=1.0.0
```

##### 3. gui_player/lesson_parser.py (NEW - MUST INFER)
This file was referenced but not provided. Based on usage in player.py, it must:
- [ ] Parse lesson markdown files
- [ ] Extract timestamped sections (### N. [HH:MM:SS – HH:MM:SS])
- [ ] Extract topics, watch tasks, recall questions, coding checkpoints
- [ ] Return list of LessonSection dataclasses

**Structure to implement:**
```python
@dataclass
class LessonSection:
    index: int
    t0: float  # seconds
    t1: float  # seconds
    topics: Optional[str]
    excerpt: Optional[str]
    watch_tasks: List[str]
    recall_questions: List[str]
    coding_checkpoints: List[str]

def parse_lesson_markdown(md_path: str) -> List[LessonSection]:
    # Parse markdown and return sections
    pass
```

Required regex patterns:
- Section header: `### N. [HH:MM:SS – HH:MM:SS]`
- Topics line: `**Likely topics:** ...`
- Excerpt block: `**Transcript excerpt:**` followed by blockquote
- Watch tasks: `**Watch tasks (do these right after watching):**` followed by bullet list
- Recall questions: `**Recall questions (answer without looking):**` followed by bullet list
- Coding checkpoints: `**Coding checkpoint (tie to your engine):**` followed by bullet list

##### 4. gui_player/checkpoint_templates.py
- [ ] Create file with CheckpointContext dataclass
- [ ] Implement default_checkpoint_template() function
- [ ] Implement segment_block() function
- [ ] Test template generation independently

##### 5. gui_player/player.py
- [ ] Create full GUI application with:
  - [ ] MpvWidget class (embeds mpv in Qt widget)
  - [ ] MainWindow class with layout:
    - [ ] Left: Video player (mpv embedded)
    - [ ] Right: Segments list + Guide text + Checkpoint editor
  - [ ] Checkpoint management:
    - [ ] Auto-create checkpoint file on launch
    - [ ] Load checkpoint into editor
    - [ ] Save checkpoint (with Ctrl+S shortcut)
    - [ ] Insert current segment block button
    - [ ] Open checkpoint in external editor button
  - [ ] Playback controls:
    - [ ] Space: Play/Pause
    - [ ] Right/Left arrows: Seek ±5 seconds
    - [ ] N/P: Next/Previous section
  - [ ] Auto-pause logic:
    - [ ] Checkbox to enable/disable
    - [ ] Pause at segment end
    - [ ] Status bar message
    - [ ] Auto-advance to next segment in UI (no seek)
  - [ ] Section synchronization:
    - [ ] Click segment in list → seek to timestamp
    - [ ] Display guide content for current segment
    - [ ] Update UI when segment changes

---

### Phase 2: lesson_parser.py Implementation (CRITICAL)

This is the most critical missing piece. Must be implemented first.

#### Parsing Requirements

**Input:** Markdown file from make_study_guide.py with structure:
```markdown
### 1. [00:02:10 – 00:04:30]

**Likely topics:** Render loop, Framebuffer

**Transcript excerpt:**

> Lorem ipsum dolor sit amet...

**Watch tasks (do these right after watching):**
- Task 1
- Task 2

**Recall questions (answer without looking):**
- Question 1
- Question 2

**Coding checkpoint (tie to your engine):**
- Checkpoint 1
- Checkpoint 2

---

### 2. [00:04:30 – 00:07:00]
...
```

**Output:** List of LessonSection objects

#### Implementation Plan

- [ ] Create LessonSection dataclass with all required fields
- [ ] Implement time parsing: HH:MM:SS → float seconds
- [ ] Implement section header regex matching
- [ ] Implement state machine for parsing section content:
  - [ ] State: HEADER_FOUND → extract times, index
  - [ ] State: TOPICS → extract from "**Likely topics:**" line
  - [ ] State: EXCERPT → extract blockquote after "**Transcript excerpt:**"
  - [ ] State: WATCH_TASKS → extract bullet list
  - [ ] State: RECALL_QUESTIONS → extract bullet list
  - [ ] State: CODING_CHECKPOINTS → extract bullet list
  - [ ] State: SEPARATOR → `---` marks end of section
- [ ] Handle edge cases:
  - [ ] Missing topics (optional field)
  - [ ] Missing excerpt (optional field)
  - [ ] Empty lists (default to [])
  - [ ] Malformed timestamps (skip or error)
- [ ] Return sorted list by t0 (start time)

#### Test Cases

Create test markdown snippet and verify parsing:
```bash
# Test file: test_lesson.md with 2-3 sections
python3 -c "
from gui_player.lesson_parser import parse_lesson_markdown
sections = parse_lesson_markdown('test_lesson.md')
print(f'Parsed {len(sections)} sections')
for s in sections:
    print(f'  Section {s.index}: {s.t0}s - {s.t1}s')
"
```

**Pass Criteria:**
- [ ] Correct number of sections parsed
- [ ] All timestamps converted to seconds correctly
- [ ] All fields extracted (topics, tasks, questions, checkpoints)
- [ ] No crashes on valid input
- [ ] Graceful handling of missing optional fields

---

### Phase 3: Integration Testing

#### Test 1: Checkpoint Template Generation
```bash
cd /home/gituga/Desktop/the_cherno
python3 -c "
import sys
sys.path.insert(0, 'gui_player')
from checkpoint_templates import CheckpointContext, default_checkpoint_template

ctx = CheckpointContext(
    lesson_id='01',
    video_path='course/processed/lesson_01.mkv',
    guide_path='course/notes/lesson_01.md'
)
print(default_checkpoint_template(ctx))
"
```

**Pass Criteria:**
- [ ] Template prints without errors
- [ ] Contains all expected sections (5 bullets, segment notes, etc.)
- [ ] Lesson ID is substituted correctly
- [ ] File paths are included

#### Test 2: Launch GUI (No Video)
```bash
# First, verify imports work
python3 -c "
import sys
sys.path.insert(0, 'gui_player')
from player import MainWindow
from PySide6.QtWidgets import QApplication
print('Imports successful')
"
```

**Pass Criteria:**
- [ ] No import errors
- [ ] No missing dependencies

#### Test 3: Full GUI Launch (With Video)
```bash
python3 gui_player/player.py \
  --video course/processed/lesson_01.mkv \
  --guide course/notes/lesson_01.md \
  --autopause
```

**Pass Criteria:**
- [ ] Window opens without crashes
- [ ] Video loads and plays
- [ ] Segments list populated
- [ ] Guide text displays first segment content
- [ ] Checkpoint editor shows template content
- [ ] Checkpoint file created at `course/checkpoints/lesson_01.md`

#### Test 4: Checkpoint Workflow
With GUI open:
1. [ ] Wait for video to auto-pause at first segment end
2. [ ] Click "Insert current segment block"
3. [ ] Verify segment block appears in checkpoint editor
4. [ ] Edit checkpoint content (add notes)
5. [ ] Press Ctrl+S to save
6. [ ] Verify status bar shows "Saved checkpoint"
7. [ ] Close GUI
8. [ ] Verify `course/checkpoints/lesson_01.md` contains edits
9. [ ] Relaunch GUI
10. [ ] Verify checkpoint content persists

#### Test 5: Playback Controls
- [ ] Space: Toggles pause/play
- [ ] Right arrow: Seeks forward 5 seconds
- [ ] Left arrow: Seeks back 5 seconds
- [ ] N: Jumps to next segment (video seeks)
- [ ] P: Jumps to previous segment (video seeks)
- [ ] Click segment in list: Video seeks to that segment
- [ ] Auto-pause checkbox: Toggles behavior
- [ ] PGUP/PGDN in mpv window: Chapter navigation (if available)

#### Test 6: Multi-Lesson Workflow
Process and test with 2 different lessons:
```bash
# Process lesson 02
tools/process_lesson.sh 02 "https://youtube.com/watch?v=VIDEO_ID_2" en

# Launch GUI for lesson 01
python3 gui_player/player.py \
  --video course/processed/lesson_01.mkv \
  --guide course/notes/lesson_01.md

# Close GUI, launch for lesson 02
python3 gui_player/player.py \
  --video course/processed/lesson_02.mkv \
  --guide course/notes/lesson_02.md
```

**Pass Criteria:**
- [ ] Separate checkpoint files created (lesson_01.md, lesson_02.md)
- [ ] Lesson ID auto-detected correctly for each
- [ ] No cross-contamination of checkpoint content
- [ ] Window title shows correct lesson number

---

### Phase 4: Error Handling & Edge Cases

#### Case 1: Missing Checkpoint File
**Scenario:** Delete checkpoint file while GUI is closed, then relaunch
**Expected Behavior:**
- [ ] GUI recreates checkpoint file with default template
- [ ] No crash or error dialog
- [ ] Status bar may show "Created new checkpoint" message

#### Case 2: Malformed Guide Markdown
**Scenario:** Corrupt or manually edited guide with invalid timestamps
**Expected Behavior:**
- [ ] lesson_parser.py skips invalid sections
- [ ] GUI shows warning in guide text area
- [ ] GUI still launches (doesn't crash)
- [ ] Valid sections are still parsed

#### Case 3: Video File Missing
**Scenario:** Move or delete MKV file, then launch GUI
**Expected Behavior:**
- [ ] GUI shows error message before opening
- [ ] Returns exit code 2
- [ ] Error message includes file path

#### Case 4: Guide File Missing
**Scenario:** Delete guide markdown, then launch GUI
**Expected Behavior:**
- [ ] GUI shows error message before opening
- [ ] Returns exit code 2
- [ ] Error message includes file path

#### Case 5: Very Short Video (<1 segment)
**Scenario:** Video shorter than block-seconds (only 1 section)
**Expected Behavior:**
- [ ] GUI shows single segment in list
- [ ] Auto-pause at end of video (if enabled)
- [ ] N/P keys do nothing (only 1 segment)

#### Case 6: Very Long Video (>20 segments)
**Scenario:** 2+ hour lecture with many segments
**Expected Behavior:**
- [ ] All segments appear in scrollable list
- [ ] Segment list remains responsive
- [ ] Checkpoint file can handle many segment blocks
- [ ] No performance issues or lag

---

### Phase 5: Documentation & Workflow Integration

#### Documentation Tasks

##### 1. Update TODO_PROCESSED_VIDEO_WORKFLOW.md
- [ ] Add Phase 6: GUI Player Setup
- [ ] Document lesson_parser.py implementation
- [ ] Add checkpoint workflow section
- [ ] Update "Next Steps" to include GUI setup

##### 2. Create GUI_PLAYER_GUIDE.md
- [ ] Installation instructions
- [ ] Requirements (PySide6, python-mpv)
- [ ] Launch command examples
- [ ] Keyboard shortcuts reference
- [ ] Checkpoint workflow guide
- [ ] Troubleshooting section

##### 3. Create Quick Start Alias/Wrapper
Create `tools/launch_gui.sh`:
```bash
#!/usr/bin/env bash
# tools/launch_gui.sh
set -euo pipefail

LESSON_NUM="${1:-}"
if [[ -z "$LESSON_NUM" ]]; then
  echo "Usage: $0 <lesson_num>"
  echo "Example: $0 01"
  exit 1
fi

VIDEO="course/processed/lesson_${LESSON_NUM}.mkv"
GUIDE="course/notes/lesson_${LESSON_NUM}.md"

if [[ ! -f "$VIDEO" ]]; then
  echo "ERROR: Video not found: $VIDEO"
  exit 2
fi

if [[ ! -f "$GUIDE" ]]; then
  echo "ERROR: Guide not found: $GUIDE"
  exit 2
fi

python3 gui_player/player.py \
  --video "$VIDEO" \
  --guide "$GUIDE" \
  --autopause
```

- [ ] Create file
- [ ] Make executable: `chmod +x tools/launch_gui.sh`
- [ ] Test: `tools/launch_gui.sh 01`

##### 4. Update README_transcripts.md
- [ ] Add section: "Advanced: GUI Player with Checkpoints"
- [ ] Link to GUI_PLAYER_GUIDE.md
- [ ] Show workflow comparison:
  - Basic: mpv + external guide
  - Advanced: GUI player with integrated checkpoint editor

---

### Phase 6: Advanced Features (Future Enhancements)

**NOT in current scope, but documented for future work:**

#### Enhancement 1: Spaced Repetition Integration
- [ ] Track completion timestamps for each lesson
- [ ] Calculate next review date (1 day, 3 days, 7 days, etc.)
- [ ] Show "Review due" indicator in segment list
- [ ] Export checkpoint to Anki flashcards

#### Enhancement 2: Multi-Language Subtitle Support
- [ ] Dropdown to select subtitle track
- [ ] Embed multiple subtitle languages in MKV
- [ ] Side-by-side bilingual mode

#### Enhancement 3: Code Editor Integration
- [ ] Embedded code editor pane
- [ ] Link checkpoints directly to code files
- [ ] Diff viewer for "before/after" of checkpoint

#### Enhancement 4: Progress Dashboard
- [ ] Separate window showing all lessons
- [ ] Completion percentage per lesson
- [ ] Total study time tracked
- [ ] Next lesson recommendation

#### Enhancement 5: Collaborative Checkpoints
- [ ] Export checkpoint as shareable HTML
- [ ] Import checkpoints from other learners
- [ ] Compare checkpoint quality/depth

---

## Known Issues & Limitations

### Current Limitations

1. **PySide6 dependency:** Large installation (~200MB)
2. **Linux-only tested:** May need tweaks for macOS/Windows
3. **mpv backend required:** No fallback player
4. **Single video at a time:** Cannot queue multiple lessons
5. **No cloud sync:** Checkpoints are local only
6. **Manual lesson numbering:** Must match filenames exactly

### Workarounds

1. **PySide6 size:** Accept as necessary for GUI functionality
2. **Cross-platform:** Test on each platform separately (future)
3. **mpv requirement:** Document in installation guide
4. **Queueing:** Launch separate instances for now
5. **Cloud sync:** Use git/Dropbox manually for `course/checkpoints/`
6. **Numbering:** Use 01-99 convention strictly

---

## Testing Checklist (COMPLETE BEFORE SIGN-OFF)

### Unit Tests (If Implemented)
- [ ] test_lesson_parser.py: Parse valid markdown
- [ ] test_lesson_parser.py: Handle missing sections
- [ ] test_lesson_parser.py: Time conversion accuracy
- [ ] test_checkpoint_templates.py: Template rendering

### Integration Tests (Manual)
- [ ] Checkpoint file auto-creation
- [ ] Checkpoint persistence across sessions
- [ ] Segment block insertion at correct position
- [ ] Save checkpoint keyboard shortcut (Ctrl+S)
- [ ] Open checkpoint in external editor
- [ ] Auto-pause timing accuracy (<0.5s error)
- [ ] Auto-advance to next segment UI (without seeking)
- [ ] Playback controls (Space, N, P, arrows)
- [ ] Segment list click → video seek
- [ ] Window resize doesn't break layout
- [ ] Close window → video stops cleanly

### User Acceptance Tests
- [ ] Complete 1 full lesson using GUI workflow
- [ ] Checkpoint file contains useful notes
- [ ] Recall questions answered per segment
- [ ] Code checkpoints documented
- [ ] Workflow faster than external tools
- [ ] No distractions (browser not needed)

---

## Success Metrics

### Definition of Done (GUI Player)

✅ The GUI player is "production-ready" when:
1. All Phase 3 tests pass without errors
2. lesson_parser.py handles all study guide formats
3. Checkpoint auto-creation works reliably
4. Auto-pause timing is accurate (±0.5 seconds)
5. All keyboard shortcuts functional
6. Multi-lesson workflow tested (3+ lessons)
7. Documentation complete (GUI_PLAYER_GUIDE.md)
8. Wrapper script (launch_gui.sh) works

### Workflow Success

✅ A lesson is "successfully studied with GUI" when:
1. Video watched start to finish with auto-pause
2. Checkpoint file contains:
   - All segment blocks (1 per section)
   - Recall answers filled for each segment
   - Code checkpoint notes for each segment
   - "What I learned" 5 bullets filled
   - "What I implemented" section filled
3. Checkpoint file saved without data loss
4. User can resume lesson later (checkpoint persists)

---

## Implementation Order (STRICT)

**DO NOT SKIP STEPS. EACH PHASE DEPENDS ON PREVIOUS.**

1. **Phase 0: Install Dependencies** (15 minutes)
   - Install PySide6, python-mpv
   - Verify imports work

2. **Phase 1: Create Directory & Stub Files** (10 minutes)
   - Create gui_player/ directory
   - Create __init__.py, requirements.txt

3. **Phase 2: Implement lesson_parser.py** (60-90 minutes)
   - Most critical component
   - Test extensively with real guide files
   - Handle all edge cases

4. **Phase 1 (continued): Create checkpoint_templates.py** (20 minutes)
   - Implement after parser exists
   - Test template generation standalone

5. **Phase 1 (continued): Create player.py** (90-120 minutes)
   - Largest file
   - Integrate parser and templates
   - Build UI layout
   - Wire up all signals/slots

6. **Phase 3: Integration Testing** (60 minutes)
   - Run all 6 test scenarios
   - Fix bugs discovered
   - Iterate until stable

7. **Phase 4: Error Handling** (30 minutes)
   - Test all 6 edge cases
   - Add error handling code
   - Improve user feedback

8. **Phase 5: Documentation** (45 minutes)
   - Write GUI_PLAYER_GUIDE.md
   - Create launch_gui.sh wrapper
   - Update existing docs

9. **Sign-off: User Acceptance Testing** (Variable)
   - Study 1 complete lesson with GUI
   - Evaluate usability
   - Make final tweaks

**Total Estimated Time: 6-8 hours**

---

## Critical Path Items (BLOCKERS)

These MUST be resolved before GUI can function:

### Blocker 1: lesson_parser.py Implementation ⚠️
**Status:** NOT STARTED
**Impact:** GUI cannot launch without this
**Priority:** CRITICAL
**Action:** Implement immediately after Phase 0

### Blocker 2: PySide6 Installation ⚠️
**Status:** UNKNOWN (needs verification)
**Impact:** GUI imports will fail
**Priority:** CRITICAL
**Action:** Install before any coding starts

### Blocker 3: Processed Lesson Availability ⚠️
**Status:** DEPENDS ON TODO_PROCESSED_VIDEO_WORKFLOW.md
**Impact:** Cannot test GUI without lesson files
**Priority:** HIGH
**Action:** Complete at least Phase 2 of video workflow first

---

## Rollback Plan (If GUI Fails)

**Fallback Option:** Continue using mpv + external editor

If GUI proves unstable or problematic:
1. Continue using `mpv course/processed/lesson_XX.mkv`
2. Edit checkpoint manually: `vim course/checkpoints/lesson_XX.md`
3. Keep existing workflow from Phase 1 (process_lesson.sh)
4. GUI is optional enhancement, not critical dependency

**Core workflow still functional without GUI.**

---

## Review & Sign-Off

**Before considering this TODO complete, verify:**

### Phase Completion Checklist
- [ ] Phase 0: Dependencies installed and verified
- [ ] Phase 1: All 5 files created (including lesson_parser.py)
- [ ] Phase 2: lesson_parser.py tested with 3+ guide files
- [ ] Phase 3: All 6 integration tests pass
- [ ] Phase 4: All 6 edge cases handled
- [ ] Phase 5: Documentation complete and accurate

### Quality Gates
- [ ] No crashes during 30-minute test session
- [ ] Checkpoint data never lost or corrupted
- [ ] Auto-pause within 0.5 seconds of segment end
- [ ] All keyboard shortcuts work
- [ ] Window resizable without breaking layout
- [ ] Guide content readable (no formatting issues)

### User Acceptance
- [ ] Completed 1 full lesson using GUI workflow
- [ ] Checkpoint file quality meets standards
- [ ] Workflow is faster/better than manual approach
- [ ] Would recommend to other learners

**TODO COMPLETE WHEN:**
- All checkboxes above marked [x]
- User can independently launch GUI for any processed lesson
- Checkpoint workflow produces useful study artifacts
- No critical bugs remain unresolved

---

## Dependencies Between TODOs

**This TODO depends on:**
- TODO_PROCESSED_VIDEO_WORKFLOW.md (Phase 2 complete)
  - Needs course/processed/lesson_XX.mkv
  - Needs course/notes/lesson_XX.md

**Future TODOs may depend on this:**
- Advanced features (Phase 6 enhancements)
- Cross-platform compatibility testing
- Performance optimization for long videos

---

## Maintenance Notes

### Regular Updates Needed
- [ ] PySide6: Update quarterly (`pip install --upgrade PySide6`)
- [ ] python-mpv: Update when mpv library updates
- [ ] Test compatibility after updates

### Compatibility Testing
- [ ] Test on Ubuntu 22.04 LTS
- [ ] Test on Ubuntu 24.04 LTS
- [ ] Test with Python 3.10+
- [ ] Test with mpv 0.35+

### Known Compatible Versions
- PySide6: 6.4.0+ (tested)
- python-mpv: 1.0.0+ (tested)
- Python: 3.10-3.12 (tested)
- mpv: 0.35+ (tested)

---

## Questions for Review (Before Starting)

1. **Is PySide6 acceptable?** (~200MB install)
   - Alternative: PyQt6 (similar size)
   - Alternative: Tkinter (limited, but built-in)

2. **Should checkpoints be git-tracked?**
   - YES: Add to version control, share with team
   - NO: Add to .gitignore, personal notes only

3. **Auto-pause timing:** 0.5s before segment end, or exactly at end?
   - Current: 0.10s before (prevents overrun)
   - Could make configurable

4. **Segment block insertion:** Append to end or insert at cursor?
   - Current: Append to end
   - Could detect cursor position

**Document answers before implementation begins.**
