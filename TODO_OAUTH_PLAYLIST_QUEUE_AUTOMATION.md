# TODO: OAuth Playlist Queue Automation (Google Device Flow + YouTube Data API)

## Goal
Authenticate once with Google OAuth (no password handling), select a playlist from your own YouTube account, export a deterministic queue TSV to `course/videos/lesson_urls.tsv`, then run batch processing.

---

## Scope (Strict)
- In scope:
  - Add `app/` auth + YouTube API modules.
  - Support Google Device Authorization Grant.
  - Export selected playlist to deterministic TSV.
  - Hand off TSV to `tools/process_playlist.sh`.
- Out of scope:
  - Any password-based login.
  - OOB OAuth flow.
  - New downloader logic inside `app/` (reuse existing pipeline).

---

## Preconditions (Must Pass Before Coding)

### P0 — Google Cloud Setup (manual, one-time)
- [ ] Create/select Google Cloud project.
- [ ] Enable **YouTube Data API v3**.
- [ ] Configure OAuth consent screen.
- [ ] Create OAuth client type: **Desktop app**.
- [ ] Record `CLIENT_ID` and `CLIENT_SECRET`.

**Gate:** Do not proceed until all 5 are complete.

### P1 — Local Repo Preconditions
- [ ] Confirm Python is available: `python3 --version`
- [ ] Install HTTP client lib: `python3 -m pip install --user requests`
- [ ] Confirm output dirs exist (or can be created): `course/videos`, `course/.auth`

**Critical check:**
- [ ] Verify `tools/process_playlist.sh` exists and is executable.

If missing:
- [ ] Create `tools/process_playlist.sh` before continuing this flow.

**Gate:** No API work proceeds unless batch handoff target exists.

---

## File Plan (No Removals)
Add exactly these files:
- [ ] `app/config.py`
- [ ] `app/token_store.py`
- [ ] `app/oauth_device.py`
- [ ] `app/youtube_client.py`
- [ ] `app/export_queue.py`
- [ ] `app/cli.py`
- [ ] `app/__init__.py`

---

## Implementation Phases

### Phase 1 — App Skeleton + Config
- [ ] Create `app/__init__.py` (empty).
- [ ] Create `app/config.py` with `AppConfig` dataclass:
  - [ ] `client_id`, `client_secret`
  - [ ] `scope=https://www.googleapis.com/auth/youtube.readonly`
  - [ ] token paths under `course/.auth`
  - [ ] device/token endpoints + YouTube API base URL

**Pass Criteria:**
- [ ] `python3 -c "from app.config import AppConfig; print('ok')"` passes.

---

### Phase 2 — Token Persistence
- [ ] Create `app/token_store.py`.
- [ ] Add `Tokens` dataclass:
  - [ ] `access_token`
  - [ ] `refresh_token`
  - [ ] `expires_at`
  - [ ] `is_expired` property with early refresh margin.
- [ ] Add `TokenStore` class:
  - [ ] `load()` returns `Tokens | None`
  - [ ] `save()` writes JSON to `course/.auth/tokens.json`

**Pass Criteria:**
- [ ] Save/load roundtrip test succeeds.
- [ ] Missing token file returns `None` (no crash).

---

### Phase 3 — Device OAuth Flow (Google)
- [ ] Create `app/oauth_device.py`.
- [ ] Implement `OAuthDeviceFlow.start()`:
  - [ ] POST to device code endpoint.
  - [ ] Parse `device_code`, `user_code`, `verification_url/verification_uri`, `expires_in`, `interval`.
- [ ] Implement `poll_tokens()`:
  - [ ] Poll token endpoint until approved/expired.
  - [ ] Handle `authorization_pending` and `slow_down` correctly.
  - [ ] Require refresh token; fail with actionable error if absent.
- [ ] Implement `refresh_access_token()` using refresh grant.

**Pass Criteria:**
- [ ] Device code request succeeds.
- [ ] Token polling obtains access + refresh token after browser approval.
- [ ] Refresh flow works after forcing expiration.

---

### Phase 4 — YouTube API Client
- [ ] Create `app/youtube_client.py`.
- [ ] Implement bearer-authenticated session.
- [ ] Implement `list_my_playlists()` with pagination.
- [ ] Implement `iter_playlist_items(playlist_id)` with pagination.
- [ ] Return normalized structs:
  - [ ] Playlist: `playlist_id`, `title`
  - [ ] PlaylistItem: `video_id`, `title`, `channel_title`

**Pass Criteria:**
- [ ] Lists at least one playlist for signed-in account.
- [ ] Enumerates playlist items in API order.
- [ ] Skips items missing `videoId` safely.

---

### Phase 5 — Deterministic TSV Export
- [ ] Create `app/export_queue.py`.
- [ ] Implement `export_tsv(items, out_tsv)`:
  - [ ] Output format: `index\turl\ttitle\tuploader`
  - [ ] URL format: `https://www.youtube.com/watch?v=<video_id>`
  - [ ] Stable ordering: preserve API item order.
  - [ ] UTF-8 output.

**Pass Criteria:**
- [ ] Writes `course/videos/lesson_urls.tsv`.
- [ ] Re-running export for unchanged playlist yields same row order.

---

### Phase 6 — CLI Orchestration
- [ ] Create `app/cli.py`.
- [ ] CLI args:
  - [ ] `--client-id` (required)
  - [ ] `--client-secret` (required)
  - [ ] `--out` (default `course/videos/lesson_urls.tsv`)
- [ ] Implement `ensure_tokens()` behavior:
  - [ ] No tokens → start device login + poll + save.
  - [ ] Expired tokens → refresh + save.
  - [ ] Valid tokens → reuse.
- [ ] Display playlists, prompt numeric selection, export selected playlist.
- [ ] Print exact next command:
  - [ ] `tools/process_playlist.sh <out.tsv> en`

**Pass Criteria:**
- [ ] Fresh login works end-to-end.
- [ ] Second run uses saved tokens (no login prompt).
- [ ] Playlist selection exports TSV without errors.

---

### Phase 7 — Batch Handoff Validation
- [ ] Run:
  - [ ] `python3 -m app.cli --client-id "$CLIENT_ID" --client-secret "$CLIENT_SECRET" --out course/videos/lesson_urls.tsv`
- [ ] Inspect TSV quickly:
  - [ ] `head -n 5 course/videos/lesson_urls.tsv`
- [ ] Process queue:
  - [ ] `tools/process_playlist.sh course/videos/lesson_urls.tsv en`

**Pass Criteria:**
- [ ] Each TSV row produces one processing unit.
- [ ] Outputs are produced by existing pipeline (raw, notes, processed) per lesson.

---

## Security + Reliability Checklist (Required)
- [ ] Never commit `course/.auth/tokens.json`.
- [ ] Add `course/.auth/` to `.gitignore` if not already present.
- [ ] Keep OAuth scope read-only (`youtube.readonly`).
- [ ] Handle token endpoint errors with clear messages.
- [ ] Handle API quota/rate errors gracefully (`403`, `429`, retries/backoff optional).
- [ ] Handle private/deleted playlist items without crashing.

---

## Operational Runbook (Post-Implementation)
1. `python3 -m pip install --user requests`
2. `python3 -m app.cli --client-id "..." --client-secret "..." --out "course/videos/lesson_urls.tsv"`
3. Complete browser authorization with shown device code.
4. `tools/process_playlist.sh course/videos/lesson_urls.tsv en`

---

## Definition of Done
- [ ] OAuth device login works with Google account (no password handling).
- [ ] Playlist picker works from authenticated account.
- [ ] Deterministic TSV queue is generated at `course/videos/lesson_urls.tsv`.
- [ ] Existing batch processor consumes TSV successfully.
- [ ] Tokens persist and refresh automatically.
- [ ] Auth artifacts are excluded from git.
