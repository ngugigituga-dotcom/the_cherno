from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

import requests

from .config import AppConfig


@dataclass
class Playlist:
    playlist_id: str
    title: str


@dataclass
class PlaylistItem:
    video_id: str
    title: str
    channel_title: str


class YouTubeClient:
    def __init__(self, cfg: AppConfig, access_token: str):
        self.cfg = cfg
        self.sess = requests.Session()
        self.sess.headers.update({"Authorization": f"Bearer {access_token}"})

    def _get(self, path: str, params: Dict) -> Dict:
        response = self.sess.get(f"{self.cfg.youtube_api_base}/{path}", params=params, timeout=30)
        response.raise_for_status()
        return response.json()

    def list_my_playlists(self, page_size: int = 50) -> List[Playlist]:
        out: List[Playlist] = []
        token: Optional[str] = None

        while True:
            params: Dict[str, str | int] = {
                "part": "snippet",
                "mine": "true",
                "maxResults": page_size,
            }
            if token:
                params["pageToken"] = token

            payload = self._get("playlists", params)
            for item in payload.get("items", []):
                out.append(Playlist(playlist_id=item["id"], title=item["snippet"]["title"]))

            token = payload.get("nextPageToken")
            if not token:
                break

        return out

    def iter_playlist_items(self, playlist_id: str, page_size: int = 50) -> Iterable[PlaylistItem]:
        token: Optional[str] = None

        while True:
            params: Dict[str, str | int] = {
                "part": "snippet,contentDetails",
                "playlistId": playlist_id,
                "maxResults": page_size,
            }
            if token:
                params["pageToken"] = token

            payload = self._get("playlistItems", params)
            for item in payload.get("items", []):
                snippet = item.get("snippet", {})
                content_details = item.get("contentDetails", {})
                video_id = content_details.get("videoId")
                if not video_id:
                    continue

                yield PlaylistItem(
                    video_id=video_id,
                    title=snippet.get("title", ""),
                    channel_title=snippet.get("videoOwnerChannelTitle", snippet.get("channelTitle", "")),
                )

            token = payload.get("nextPageToken")
            if not token:
                break
