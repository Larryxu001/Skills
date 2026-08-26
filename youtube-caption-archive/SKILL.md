---
name: youtube-caption-archive
description: Use a local Python tool to archive public YouTube channel captions into playable HTML pages, video lists, and CSV metadata without downloading video files.
metadata:
  short-description: Archive YouTube captions into local HTML
---

# YouTube Caption Archive

Use this skill when the user wants to archive a YouTube channel's public video list, captions, publish times, view counts, likes, comments, and local HTML pages for study or research.

## Core Tool

Prefer the repository's single-file Python CLI. For the minimum usable setup, `scripts/youtube_caption.py` is enough: it can archive channels, generate pages, remember the last channel, and open the local archive over HTTP.

If this skill is installed as a standalone skill rather than used inside the source repository, copy these bundled files into a user workspace as needed:

- `scripts/youtube_caption.py`
- `scripts/open_archive.py` only for compatibility with older workflows
- `assets/channels.example.json` only for multi-channel config mode
- `assets/start-youtube-caption-archive.command` on macOS, optionally renamed to `开始抓取 YouTube 字幕.command`
- `assets/start-youtube-caption-archive.bat` on Windows, optionally renamed to `开始抓取 YouTube 字幕.bat`
- `assets/continue-last-channel.command` and `assets/continue-last-channel.bat` when the user wants a double-click "continue last channel" launcher
- for polished macOS local archives, run `youtube_caption.py` once or call its launcher generation helpers so `.app` launchers are generated; prefer `.app` over `.command`
- Windows `.exe` builds should be produced on Windows with PyInstaller; keep `.bat` as a fallback until an exe release artifact exists

For non-technical macOS users, prefer `.app` launchers. Start/continue apps may open Terminal to show long-running progress; channel viewing apps should avoid Terminal and open the browser directly. Keep `.command` only as a compatibility/debugging fallback. Keep prompts and defaults inside `youtube_caption.py` so there is one source of truth.

The simplest command-line interactive run is:

```bash
python3 youtube_caption.py --interactive
```

It prompts for a channel URL, defaults to 100 videos per run, archives the channel, remembers it, then opens the just-processed channel page when run with `--open-after`.

To continue the last channel:

```bash
python3 youtube_caption.py --resume-last --output archive --open-after
```

For direct command-line use:

```bash
python3 youtube_caption.py --channel "https://www.youtube.com/@handle" --output archive
```

For multiple channels, copy `channels.example.json` to `channels.json`, edit the URLs, then run:

```bash
python3 youtube_caption.py --config channels.json --output archive
```

The tool:

- does not download video files;
- normalizes channel homepages to `/videos`;
- uses human captions first, then automatic captions;
- creates a root `index.html`, per-channel `index.html`, one HTML file per video, and `videos.csv`;
- creates playable no-caption pages when a video has no YouTube captions;
- uses local HTTP because direct `file://` playback is unreliable for YouTube embeds;
- creates macOS `.app` launchers for viewing channel archives without opening Terminal, while keeping `.command` launchers for compatibility/debugging;
- uses `.caption-archive.json` for incremental state, so repeated runs skip completed videos.

## Operating Defaults

Use conservative defaults unless the user asks otherwise:

- batch size: 100, but suggest 50 after YouTube rate limits
- delay: 2 seconds
- timezone: `Asia/Shanghai` if the user is Chinese-speaking or in China context; otherwise use the user's requested timezone or local context
- languages: `zh-Hans,zh-Hant,zh.*,en.*,en`

For a quick test, run with `--limit 3`.

For large channels, prefer batches of 50–100 and rerun rather than trying to process everything aggressively. If YouTube returns HTTP 429 / Too Many Requests, stop increasing volume and tell the user to wait 30–60 minutes; completed records are already saved.

## Viewing Results

Open generated archives with the single-file CLI:

```bash
python3 youtube_caption.py --open --output archive
```

Older workflows can still use:

```bash
python3 open_archive.py --root archive --page index.html
```

On macOS prefer the generated `.app` launcher inside each channel folder; it avoids Terminal windows. Keep `.command` only for compatibility/debugging. On Windows use the generated `.bat` launcher.

## Metadata Backfill

To refresh old records' publish time, views, likes, and comments without adding new videos:

```bash
python3 youtube_caption.py --config channels.json --output archive --limit 0 --metadata-limit 100
```

This reads YouTube metadata only and saves progress after each successful video.

## Boundaries

If a video has no YouTube captions, do not promise a transcript. The current tool creates a playable no-caption page. Local Whisper or a cloud transcription API is a separate extension and may require downloading or temporarily processing audio.

If YouTube returns bot checks, login requirements, region restrictions, or unavailable videos, do not increase request pressure. Recommend waiting, lowering the batch size, increasing delay, or discussing a cookie-supported mode only with explicit user approval.
