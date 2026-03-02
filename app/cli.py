from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from .config import AppConfig
from .export_queue import export_tsv
from .oauth_device import OAuthDeviceFlow
from .token_store import TokenStore
from .youtube_client import Playlist, YouTubeClient


def ensure_tokens(cfg: AppConfig) -> str:
    store = TokenStore(cfg.token_path)
    flow = OAuthDeviceFlow(cfg)

    tokens = store.load()
    if tokens is None:
        device_code = flow.start()
        print("Login required.")
        print(f"1) Open: {device_code.verification_url}")
        print(f"2) Enter code: {device_code.user_code}")
        print("Waiting for authorization...")
        tokens = flow.poll_tokens(device_code)
        store.save(tokens)
        return tokens.access_token

    if tokens.is_expired:
        refreshed = flow.refresh_access_token(tokens.refresh_token)
        store.save(refreshed)
        return refreshed.access_token

    return tokens.access_token


def _print_playlists(playlists: list[Playlist]) -> None:
    print("Playlists:")
    for idx, playlist in enumerate(playlists, start=1):
        print(f"{idx:02d}. {playlist.title}  ({playlist.playlist_id})")


def _select_playlist(playlists: list[Playlist], playlist_id: str | None, playlist_name: str | None) -> Playlist:
    if playlist_id:
        for playlist in playlists:
            if playlist.playlist_id == playlist_id:
                return playlist
        raise SystemExit(f"Playlist ID not found: {playlist_id}")

    if playlist_name:
        lowered = playlist_name.strip().lower()
        matches = [p for p in playlists if p.title.strip().lower() == lowered]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise SystemExit(f"Multiple playlists matched name '{playlist_name}'. Use --playlist-id.")
        raise SystemExit(f"Playlist name not found: {playlist_name}")

    if not sys.stdin.isatty():
        raise SystemExit("Non-interactive terminal requires --playlist-id or --playlist-name.")

    _print_playlists(playlists)
    raw = input("Select playlist number: ").strip()
    try:
        selected_idx = int(raw)
    except ValueError as exc:
        raise SystemExit(f"Invalid selection '{raw}'. Enter a numeric index.") from exc

    if selected_idx < 1 or selected_idx > len(playlists):
        raise SystemExit(f"Selection out of range: {selected_idx}")

    return playlists[selected_idx - 1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-id", required=True)
    parser.add_argument("--client-secret", required=True)
    parser.add_argument("--out", default="course/videos/lesson_urls.tsv")
    parser.add_argument("--playlist-id", default=None)
    parser.add_argument("--playlist-name", default=None)
    parser.add_argument("--list-playlists", action="store_true")
    parser.add_argument("--run-process", action="store_true")
    parser.add_argument("--lang", default="en")
    args = parser.parse_args()

    if args.playlist_id and args.playlist_name:
        raise SystemExit("Use only one of --playlist-id or --playlist-name.")

    cfg = AppConfig(client_id=args.client_id, client_secret=args.client_secret)
    access_token = ensure_tokens(cfg)

    yt = YouTubeClient(cfg, access_token)
    playlists = yt.list_my_playlists()
    if not playlists:
        print("No playlists found.")
        return 1

    if args.list_playlists:
        _print_playlists(playlists)
        return 0

    selected = _select_playlist(playlists, args.playlist_id, args.playlist_name)
    items = list(yt.iter_playlist_items(selected.playlist_id))

    out_path = Path(args.out)
    export_tsv(items, out_path)
    print(f"Wrote queue TSV: {out_path}")

    process_cmd = ["tools/process_playlist.sh", str(out_path), args.lang]
    if args.run_process:
        subprocess.run(process_cmd, check=True)
    else:
        print("Next:")
        print(f"  {' '.join(process_cmd)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
