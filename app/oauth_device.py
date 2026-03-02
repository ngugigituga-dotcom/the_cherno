from __future__ import annotations

import time
from dataclasses import dataclass

import requests

from .config import AppConfig
from .token_store import Tokens


@dataclass
class DeviceCode:
    device_code: str
    user_code: str
    verification_url: str
    expires_in: int
    interval: int


class OAuthDeviceFlow:
    def __init__(self, cfg: AppConfig):
        self.cfg = cfg

    def start(self) -> DeviceCode:
        response = requests.post(
            self.cfg.device_code_endpoint,
            data={
                "client_id": self.cfg.client_id,
                "scope": self.cfg.scope,
            },
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()

        verification_url = payload.get("verification_url") or payload.get("verification_uri")
        if not verification_url:
            raise RuntimeError(f"Device code response missing verification URL: {payload}")

        return DeviceCode(
            device_code=payload["device_code"],
            user_code=payload["user_code"],
            verification_url=verification_url,
            expires_in=int(payload["expires_in"]),
            interval=int(payload.get("interval", 5)),
        )

    def poll_tokens(self, dc: DeviceCode) -> Tokens:
        deadline = time.time() + dc.expires_in

        while time.time() < deadline:
            response = requests.post(
                self.cfg.token_endpoint,
                data={
                    "client_id": self.cfg.client_id,
                    "client_secret": self.cfg.client_secret,
                    "device_code": dc.device_code,
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                },
                timeout=30,
            )

            if response.status_code == 200:
                payload = response.json()
                refresh = payload.get("refresh_token")
                if not refresh:
                    raise RuntimeError("No refresh_token returned. Re-consent may be required.")
                return Tokens(
                    access_token=payload["access_token"],
                    refresh_token=refresh,
                    expires_at=time.time() + int(payload["expires_in"]),
                )

            payload = response.json()
            err = payload.get("error", "")
            if err in ("authorization_pending", "slow_down"):
                time.sleep(dc.interval + (2 if err == "slow_down" else 0))
                continue
            raise RuntimeError(f"Device flow failed: {payload}")

        raise RuntimeError("Device code expired before authorization completed.")

    def refresh_access_token(self, refresh_token: str) -> Tokens:
        response = requests.post(
            self.cfg.token_endpoint,
            data={
                "client_id": self.cfg.client_id,
                "client_secret": self.cfg.client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        return Tokens(
            access_token=payload["access_token"],
            refresh_token=refresh_token,
            expires_at=time.time() + int(payload["expires_in"]),
        )
