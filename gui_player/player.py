#!/usr/bin/env python3
# gui_player/player.py
from __future__ import annotations

import argparse
import os
import re
import sys
from typing import List, Optional

from PySide6 import QtCore, QtWidgets, QtGui
import mpv  # python-mpv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lesson_parser import LessonSection, parse_lesson_markdown
from checkpoint_templates import CheckpointContext, default_checkpoint_template, segment_block


LESSON_ID_RE = re.compile(r"lesson_(\d{2})", re.IGNORECASE)


class MpvWidget(QtWidgets.QWidget):
    """A QWidget that hosts an mpv video output using the window ID."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_NativeWindow, True)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontCreateNativeAncestors, True)
        self.setMinimumSize(640, 360)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, video_path: str, lesson_md: str, autopause: bool):
        super().__init__()
        self.video_path = os.path.abspath(video_path)
        self.lesson_md = os.path.abspath(lesson_md)
        self.autopause_enabled = autopause

        self.lesson_id = self._infer_lesson_id(self.video_path, self.lesson_md) or "01"
        self.checkpoint_path = os.path.abspath(f"course/checkpoints/lesson_{self.lesson_id}.md")

        self.setWindowTitle(f"Course Player — Lesson {self.lesson_id}")
        self.resize(1400, 800)

        # --- parse guide
        self.sections: List[LessonSection] = parse_lesson_markdown(self.lesson_md)
        self.current_section_index: int = 0

        # --- UI layout
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        self.video_widget = MpvWidget()

        # Left: video only (embedded)
        # Right: segments + guide + checkpoint editor
        self.segment_list = QtWidgets.QListWidget()
        self.segment_list.setMinimumWidth(340)
        self.segment_list.itemClicked.connect(self.on_segment_clicked)

        self.autopause_cb = QtWidgets.QCheckBox("Auto-pause at segment end")
        self.autopause_cb.setChecked(self.autopause_enabled)
        self.autopause_cb.stateChanged.connect(self.on_autopause_toggle)

        self.guide_text = QtWidgets.QTextEdit()
        self.guide_text.setReadOnly(True)

        # Checkpoint UI
        self.checkpoint_edit = QtWidgets.QTextEdit()
        self.checkpoint_edit.setReadOnly(False)

        self.btn_insert_segment = QtWidgets.QPushButton("Insert current segment block")
        self.btn_insert_segment.clicked.connect(self.insert_current_segment_block)

        self.btn_save_checkpoint = QtWidgets.QPushButton("Save checkpoint")
        self.btn_save_checkpoint.clicked.connect(self.save_checkpoint)

        self.btn_open_checkpoint = QtWidgets.QPushButton("Open checkpoint file")
        self.btn_open_checkpoint.clicked.connect(self.open_checkpoint_external)

        # Right panel layout
        right_panel = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_panel)

        right_layout.addWidget(QtWidgets.QLabel("Segments"))
        right_layout.addWidget(self.segment_list, 1)
        right_layout.addWidget(self.autopause_cb)

        right_layout.addWidget(QtWidgets.QLabel("Guide (current segment)"))
        right_layout.addWidget(self.guide_text, 2)

        right_layout.addWidget(QtWidgets.QLabel("Checkpoint (editable)"))
        right_layout.addWidget(self.checkpoint_edit, 2)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addWidget(self.btn_insert_segment)
        btn_row.addWidget(self.btn_save_checkpoint)
        btn_row.addWidget(self.btn_open_checkpoint)
        right_layout.addLayout(btn_row)

        splitter = QtWidgets.QSplitter()
        splitter.addWidget(self.video_widget)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        layout = QtWidgets.QVBoxLayout(central)
        layout.addWidget(splitter)

        # --- populate segments list
        self.populate_segments()

        # --- ensure checkpoint exists and load it
        self.ensure_checkpoint_file()
        self.load_checkpoint_into_editor()

        # --- mpv player
        self.player = mpv.MPV(
            vo="gpu-next",
            hwdec="auto",
            input_default_bindings=True,
            input_vo_keyboard=True,
            osc=True,
        )

        # Embed mpv output into the widget
        wid = int(self.video_widget.winId())
        self.player.wid = wid

        # Observe playback time for autopause
        self.player.observe_property("time-pos", self.on_time_pos)

        # Load file
        self.player.command("loadfile", self.video_path)
        self.sync_ui_to_section(0)

        # Keyboard shortcuts
        QtGui.QShortcut(QtGui.QKeySequence("Space"), self, activated=self.toggle_pause)
        QtGui.QShortcut(QtGui.QKeySequence("Right"), self, activated=lambda: self.seek_relative(5))
        QtGui.QShortcut(QtGui.QKeySequence("Left"), self, activated=lambda: self.seek_relative(-5))
        QtGui.QShortcut(QtGui.QKeySequence("N"), self, activated=self.next_section)
        QtGui.QShortcut(QtGui.QKeySequence("P"), self, activated=self.prev_section)
        QtGui.QShortcut(QtGui.QKeySequence("Ctrl+S"), self, activated=self.save_checkpoint)

    # ---------------- Lesson/Checkpoint helpers ----------------

    @staticmethod
    def _infer_lesson_id(video_path: str, guide_path: str) -> Optional[str]:
        for p in (video_path, guide_path):
            m = LESSON_ID_RE.search(os.path.basename(p))
            if m:
                return m.group(1)
        return None

    def ensure_checkpoint_file(self) -> None:
        os.makedirs(os.path.dirname(self.checkpoint_path), exist_ok=True)
        if os.path.exists(self.checkpoint_path):
            return
        ctx = CheckpointContext(lesson_id=self.lesson_id, video_path=self.video_path, guide_path=self.lesson_md)
        with open(self.checkpoint_path, "w", encoding="utf-8") as f:
            f.write(default_checkpoint_template(ctx))

    def load_checkpoint_into_editor(self) -> None:
        try:
            with open(self.checkpoint_path, "r", encoding="utf-8") as f:
                self.checkpoint_edit.setPlainText(f.read())
        except Exception as e:
            self.checkpoint_edit.setPlainText(f"ERROR loading checkpoint: {e}\nPath: {self.checkpoint_path}")

    def save_checkpoint(self) -> None:
        try:
            os.makedirs(os.path.dirname(self.checkpoint_path), exist_ok=True)
            with open(self.checkpoint_path, "w", encoding="utf-8") as f:
                f.write(self.checkpoint_edit.toPlainText())
            self.statusBar().showMessage(f"Saved checkpoint: {self.checkpoint_path}", 3000)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Save error", f"Failed to save checkpoint:\n{e}")

    def open_checkpoint_external(self) -> None:
        # Opens with default app (editor)
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(self.checkpoint_path))

    def insert_current_segment_block(self) -> None:
        if not self.sections:
            return
        s = self.sections[self.current_section_index]
        block = segment_block(
            lesson_id=self.lesson_id,
            seg_index=s.index,
            t0_hms=self.format_hms(s.t0),
            t1_hms=self.format_hms(s.t1),
            topics=s.topics or "",
        )

        cursor = self.checkpoint_edit.textCursor()
        cursor.movePosition(QtGui.QTextCursor.MoveOperation.End)
        cursor.insertText("\n" + block)
        self.checkpoint_edit.setTextCursor(cursor)
        self.statusBar().showMessage("Inserted segment block into checkpoint.", 2000)

    # ---------------- UI ----------------

    def populate_segments(self):
        self.segment_list.clear()
        for s in self.sections:
            t0 = self.format_hms(s.t0)
            t1 = self.format_hms(s.t1)
            title = f"{s.index:02d}. {t0}–{t1}"
            if s.topics:
                title += f"  |  {s.topics}"
            self.segment_list.addItem(title)

    def sync_ui_to_section(self, idx: int):
        if not self.sections:
            self.guide_text.setPlainText(
                "No timestamped sections found in lesson markdown.\n"
                "Ensure headings look like: ### 1. [00:00:00 – 00:02:30]"
            )
            return

        idx = max(0, min(idx, len(self.sections) - 1))
        self.current_section_index = idx

        self.segment_list.setCurrentRow(idx)

        s = self.sections[idx]
        text = []
        text.append(f"Segment {s.index}  ({self.format_hms(s.t0)} – {self.format_hms(s.t1)})")
        if s.topics:
            text.append(f"Topics: {s.topics}")
        text.append("")

        if s.excerpt:
            text.append("Transcript excerpt:")
            text.append(s.excerpt.strip())
            text.append("")

        if s.watch_tasks:
            text.append("Watch tasks:")
            for t in s.watch_tasks:
                text.append(f"  - {t}")
            text.append("")

        if s.recall_questions:
            text.append("Recall questions:")
            for q in s.recall_questions:
                text.append(f"  - {q}")
            text.append("")

        if s.coding_checkpoints:
            text.append("Coding checkpoint:")
            for c in s.coding_checkpoints:
                text.append(f"  - {c}")
            text.append("")

        self.guide_text.setPlainText("\n".join(text))

    def on_segment_clicked(self, _item: QtWidgets.QListWidgetItem):
        row = self.segment_list.currentRow()
        if 0 <= row < len(self.sections):
            self.seek_to_section(row)

    def on_autopause_toggle(self):
        self.autopause_enabled = self.autopause_cb.isChecked()

    # ---------------- Playback ----------------

    def toggle_pause(self):
        paused = bool(self.player.pause)
        self.player.pause = not paused

    def seek_relative(self, seconds: float):
        self.player.command("seek", seconds, "relative")

    def seek_to_section(self, idx: int):
        self.sync_ui_to_section(idx)
        t0 = self.sections[idx].t0
        self.player.command("seek", t0, "absolute")
        self.player.pause = False

    def next_section(self):
        self.seek_to_section(min(self.current_section_index + 1, len(self.sections) - 1))

    def prev_section(self):
        self.seek_to_section(max(self.current_section_index - 1, 0))

    # ---------------- Autopause logic ----------------

    def on_time_pos(self, _name, value):
        if value is None or not self.sections:
            return
        if not self.autopause_enabled:
            return

        cur = self.sections[self.current_section_index]
        if value >= (cur.t1 - 0.10):
            self.player.pause = True
            self.statusBar().showMessage("Paused at end of segment. Write recall + checkpoint, then resume.", 4000)

            # Advance selection to next segment (do not seek)
            if self.current_section_index < len(self.sections) - 1:
                self.sync_ui_to_section(self.current_section_index + 1)

    # ---------------- Utility ----------------

    @staticmethod
    def format_hms(seconds: float) -> str:
        s = int(seconds + 0.5)
        hh = s // 3600
        mm = (s % 3600) // 60
        ss = s % 60
        return f"{hh:02d}:{mm:02d}:{ss:02d}"


def main() -> int:
    ap = argparse.ArgumentParser(description="Custom GUI course player (mpv embedded) with guide + checkpoint editor.")
    ap.add_argument("--video", required=True, help="Path to processed MKV (course/processed/lesson_XX.mkv)")
    ap.add_argument("--guide", required=True, help="Path to lesson markdown (course/notes/lesson_XX.md)")
    ap.add_argument("--autopause", action="store_true", help="Auto-pause at the end of each segment")
    args = ap.parse_args()

    if not os.path.exists(args.video):
        print(f"ERROR: video not found: {args.video}")
        return 2
    if not os.path.exists(args.guide):
        print(f"ERROR: guide not found: {args.guide}")
        return 2

    app = QtWidgets.QApplication([])
    w = MainWindow(args.video, args.guide, args.autopause)
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
