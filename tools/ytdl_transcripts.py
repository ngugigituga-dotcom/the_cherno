#!/usr/bin/env python3
"""
Downloads captions for one or more YouTube URLs, cleans to text, and organizes by channel/video.

Usage:
    python3 tools/ytdl_transcripts.py --lang en <URL1> [URL2 ...]
    python3 tools/ytdl_transcripts.py --lang en --sleep-interval 1 <URL1> [URL2 ...]

Output structure:
    transcripts/<channel_slug>/<video_slug>/
      - meta.json
      - captions.vtt (if available)
      - transcript.txt

Rate Limiting:
    If you hit YouTube rate limits, run less aggressively:
    - Process one URL at a time instead of batch processing
    - Add --sleep-interval 1 to add 1 second delay between requests
    - Example: python3 tools/ytdl_transcripts.py --lang en --sleep-interval 1 <URL>
"""

import argparse
import json
import os
import re
import sys
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse, parse_qs

try:
    import yt_dlp
except ImportError:
    print("Missing: yt-dlp library. Install with: pip install yt-dlp", file=sys.stderr)
    sys.exit(2)


def slugify(text):
    """Create safe folder name from arbitrary text."""
    # Keep alnum, space, dot, dash, underscore
    text = re.sub(r'[^a-zA-Z0-9\s._-]', '', text)
    # Collapse spaces to underscore
    text = re.sub(r'\s+', '_', text)
    # Remove leading/trailing underscores
    text = re.sub(r'^_+|_+$', '', text)
    # Remove duplicate underscores
    text = re.sub(r'_+', '_', text)
    return text


def vtt_to_text(vtt_file, txt_file):
    """Convert VTT subtitles to plain text transcript."""
    with open(vtt_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    output = []
    for line in lines:
        line = line.rstrip('\r\n')
        
        # Skip header and metadata
        if line.startswith('WEBVTT') or \
           line.startswith('Kind:') or \
           line.startswith('Language:') or \
           line.startswith('NOTE') or \
           line.startswith('STYLE') or \
           line.startswith('REGION'):
            continue
        
        # Skip timestamp lines
        if '-->' in line or re.match(r'^\d{2}:\d{2}:\d{2}\.\d{3}', line) or \
           re.match(r'^\d{2}:\d{2}\.\d{3}', line):
            continue
        
        # Skip cue numbers (lines that are just digits)
        if line.isdigit():
            continue
        
        # Remove HTML tags
        line = re.sub(r'<[^>]+>', '', line)
        
        # Skip empty lines
        if not line.strip():
            continue
        
        output.append(line)
    
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output))


def get_video_id(url):
    """Extract video ID from YouTube URL."""
    # Handle different YouTube URL formats
    parsed = urlparse(url)
    
    if parsed.hostname in ('youtube.com', 'www.youtube.com'):
        if parsed.path == '/watch':
            return parse_qs(parsed.query).get('v', [None])[0]
        elif parsed.path.startswith('/embed/'):
            return parsed.path.split('/')[-1]
    elif parsed.hostname in ('youtu.be', 'www.youtu.be'):
        return parsed.path.lstrip('/')
    
    return None


def fetch_video(url, lang, out_root, sleep_interval=0):
    """Download transcript and metadata for a single video.
    
    Args:
        url: YouTube URL
        lang: Language code for captions
        out_root: Output root directory
        sleep_interval: Seconds to sleep between requests (default: 0, prevents rate limiting)
    """
    print(f"==> Processing: {url}")
    
    # Remove playlist parameter to fetch only single video
    if '&list=' in url:
        url = url.split('&list=')[0]
    
    # Extract metadata first (quietly)
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'noplaylist': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        print(f"    ERROR: Failed to fetch metadata: {e}", file=sys.stderr)
        return False
    
    title = info.get('title', 'Unknown')
    channel = info.get('channel', 'Unknown')
    upload_date = info.get('upload_date', 'Unknown')
    duration = info.get('duration_string', 'Unknown')
    
    channel_slug = slugify(channel)
    video_slug = slugify(title)
    out_dir = Path(out_root) / channel_slug / video_slug
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Write metadata
    meta_file = out_dir / 'meta.json'
    meta = {
        'url': url,
        'channel': channel,
        'title': title,
        'upload_date': upload_date,
        'duration': duration
    }
    with open(meta_file, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    
    # Download auto-generated captions using subprocess call to yt-dlp
    # This follows the proven terminal approach:
    # yt-dlp --write-auto-subs --sub-lang en --skip-download <URL>
    print(f"    Downloading captions...")
    
    # Run in the output directory so VTT file is created there
    original_cwd = os.getcwd()
    try:
        os.chdir(out_dir)
        
        # Build yt-dlp command with optional rate-limiting
        cmd = ['yt-dlp', '--write-auto-subs', '--sub-lang', lang, '--skip-download']
        if sleep_interval > 0:
            cmd.extend(['--sleep-interval', str(sleep_interval)])
        cmd.append(url)
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode != 0 and 'No data found' not in result.stderr:
            print(f"    WARNING: yt-dlp returned code {result.returncode}", file=sys.stderr)
            if result.stderr:
                print(f"    {result.stderr[:200]}", file=sys.stderr)
    finally:
        os.chdir(original_cwd)
    
    # Find the downloaded VTT file
    # yt-dlp names it as "<Title> [<VIDEO_ID>].<lang>.vtt"
    vtt_files = list(out_dir.glob('*.vtt'))
    if not vtt_files:
        print(f"    WARNING: No captions available for lang='{lang}' (skipping transcript).")
        return False
    
    vtt_file = vtt_files[0]
    
    # Rename to standard captions.vtt for consistency
    captions_file = out_dir / 'captions.vtt'
    if vtt_file != captions_file:
        vtt_file.rename(captions_file)
        vtt_file = captions_file
    
    # Convert to text using the proven grep-like approach
    # Removes timestamps, cue numbers, header lines, and HTML tags
    txt_file = out_dir / 'transcript.txt'
    vtt_to_text(str(vtt_file), str(txt_file))
    print(f"    Saved: {txt_file}")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Download YouTube transcripts and organize by channel/video'
    )
    parser.add_argument(
        '--lang',
        default='en',
        help='Language code for captions (default: en)'
    )
    parser.add_argument(
        '--sleep-interval',
        type=float,
        default=0,
        help='Seconds to sleep between requests (prevents rate limiting, default: 0). Use 1 for safer batch downloads.'
    )
    parser.add_argument(
        'urls',
        nargs='+',
        help='YouTube URL(s)'
    )
    
    args = parser.parse_args()
    
    out_root = 'transcripts'
    Path(out_root).mkdir(exist_ok=True)
    
    for url in args.urls:
        try:
            fetch_video(url, args.lang, out_root, args.sleep_interval)
        except Exception as e:
            print(f"    ERROR: {e}", file=sys.stderr)
    
    print()
    print("Done. Search with:")
    print("  grep -r \"<term>\" transcripts/")


if __name__ == '__main__':
    main()
