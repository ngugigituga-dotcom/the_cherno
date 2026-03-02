# YouTube Learning Pipeline (Ubuntu)

## Prereqs
```bash
sudo apt update
sudo apt install -y yt-dlp ffmpeg mpv python3-pip ripgrep
python3 -m pip install --user requests PySide6 python-mpv
```

## OAuth Playlist Queue (Google Device Flow)
```bash
python3 -m app.cli \
  --client-id "YOUR_DESKTOP_CLIENT_ID" \
  --client-secret "YOUR_DESKTOP_CLIENT_SECRET" \
  --playlist-id "YOUR_PLAYLIST_ID" \
  --out "course/videos/lesson_urls.tsv"
```

Optional helpers:
- List playlists only:
```bash
python3 -m app.cli --client-id "..." --client-secret "..." --list-playlists
```
- Export and immediately process:
```bash
python3 -m app.cli \
  --client-id "..." \
  --client-secret "..." \
  --playlist-id "..." \
  --out "course/videos/lesson_urls.tsv" \
  --run-process --lang en
```

## Process Existing Queue
```bash
tools/process_playlist.sh course/videos/lesson_urls.tsv en
```

## Launch GUI Player
```bash
tools/launch_gui.sh 01 --autopause
```

## Security Note
- OAuth tokens are stored in `course/.auth/tokens.json` with owner-only permissions.
- `course/.auth/` is ignored by git.
