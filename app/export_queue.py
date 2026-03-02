from __future__ import annotations

from pathlib import Path
from typing import List

from .youtube_client import PlaylistItem


def _clean_field(value: str) -> str:
    return value.replace("\t", " ").replace("\r", " ").replace("\n", " ").strip()


def export_tsv(items: List[PlaylistItem], out_tsv: Path) -> None:
    out_tsv.parent.mkdir(parents=True, exist_ok=True)

    with out_tsv.open("w", encoding="utf-8") as handle:
        for index, item in enumerate(items, start=1):
            url = f"https://www.youtube.com/watch?v={item.video_id}"
            title = _clean_field(item.title)
            uploader = _clean_field(item.channel_title)
            handle.write(f"{index}\t{url}\t{title}\t{uploader}\n")
