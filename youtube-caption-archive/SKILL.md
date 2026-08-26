---
name: youtube-caption-archive
description: Use a local Python tool to archive public YouTube channel captions into playable HTML pages, video lists, and CSV metadata without downloading video files.
metadata:
  short-description: Archive YouTube captions into local HTML
---

# YouTube Caption Archive

Use this skill when the user wants to archive a YouTube channel's public video list, captions, publish times, view counts, likes, comments, and local HTML pages for study or research.

## Core Tool

Prefer the repository's single-file Python CLI. For the minimum usable setup, `scripts/youtube_caption.py` is enough: it can archive channels, generate pages, and open the local archive over HTTP.

If this skill is installed as a standalone skill rather than used inside the source repository, copy these bundled files into a user workspace as needed:

- `scripts/youtube_caption.py`
- `scripts/open_archive.py` only for compatibility with older workflows
- `assets/channels.example.json` only for multi-channel config mode
- `assets/start-youtube-caption-archive.command` on macOS, optionally renamed to `开始抓取 YouTube 字幕.command`
- `assets/start-youtube-caption-archive.bat` on Windows, optionally renamed to `开始抓取 YouTube 字幕.bat`

For non-technical users, prefer the double-click launchers above: they prompt for a YouTube channel URL, default to a conservative batch size, archive the channel, then open the generated result automatically.

The simplest command-line interactive run is:

```bash
python3 youtube_caption.py --interactive
```

Then open results with:

```bash
python3 youtube_caption.py --open --output archive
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
- uses local HTTP via `open_archive.py` because direct `file://` playback is unreliable for YouTube embeds;
- uses `.caption-archive.json` for incremental state, so repeated runs skip completed videos.

## Operating Defaults

Use conservative defaults unless the user asks otherwise:

- batch size: 50
- delay: 2 seconds
- timezone: `Asia/Shanghai` if the user is Chinese-speaking or in China context; otherwise use the user's requested timezone or local context
- languages: `zh-Hans,zh-Hant,zh.*,en.*,en`

For a quick test, run with `--limit 3`.

For large channels, prefer batches of 50–100 and rerun rather than trying to process everything aggressively.

## Viewing Results

Open generated archives with the single-file CLI:

```bash
python3 youtube_caption.py --open --output archive
```

Older workflows can still use:

```bash
python3 open_archive.py --root archive --page index.html
```

On macOS the generated `.command` launchers can be double-clicked. On Windows the generated `.bat` launchers can be double-clicked.

## Metadata Backfill

To refresh old records' publish time, views, likes, and comments without adding new videos:

```bash
python3 youtube_caption.py --config channels.json --output archive --limit 0 --metadata-limit 100
```

This reads YouTube metadata only and saves progress after each successful video.

## Boundaries

If a video has no YouTube captions, do not promise a transcript. The current tool creates a playable no-caption page. Local Whisper or a cloud transcription API is a separate extension and may require downloading or temporarily processing audio.

If YouTube returns bot checks, login requirements, region restrictions, or unavailable videos, do not increase request pressure. Recommend waiting, lowering the batch size, increasing delay, or discussing a cookie-supported mode only with explicit user approval.
