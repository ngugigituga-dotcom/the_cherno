from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    client_id: str
    client_secret: str
    scope: str = "https://www.googleapis.com/auth/youtube.readonly"

    token_dir: Path = Path("course/.auth")
    token_path: Path = Path("course/.auth/tokens.json")

    device_code_endpoint: str = "https://oauth2.googleapis.com/device/code"
    token_endpoint: str = "https://oauth2.googleapis.com/token"
    youtube_api_base: str = "https://www.googleapis.com/youtube/v3"
