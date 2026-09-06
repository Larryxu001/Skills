---
name: youtube-caption-archive
description: Archive public YouTube channel video lists, captions, publish metadata, and playable local HTML; optionally generate timestamped AI captions when YouTube has none. Use for running, maintaining, or packaging YouTube Transcript archives and desktop applications.
metadata:
  short-description: Build local YouTube transcript archives
---

# YouTube Transcript Archive

Use `scripts/youtube_caption.py` as the reusable backend. The complete macOS and Windows application source is in `product/`.

## Archive workflow

For a normal request such as “抓取这个博主的全部视频及字幕”:

1. Ask for a public channel homepage only if none was provided.
2. Run the backend against a user-approved output folder.
3. Preserve existing channel state and incrementally skip completed videos.
4. Report completed, skipped, queued-for-retry, and no-caption counts.

```bash
python3 scripts/youtube_caption.py \
  --channel "https://www.youtube.com/@handle" \
  --output archive \
  --limit 100
```

Use `--limit 0` in direct/GUI mode to attempt all unarchived videos. For large channels, 50–100 per run is safer. If YouTube returns rate limiting or verification, stop increasing request pressure; completed work and retry state are preserved.

## Output guarantees

The backend:

- accepts channel homepages and native or percent-encoded Chinese handles;
- adds `/videos` automatically;
- prefers human captions, then YouTube automatic captions;
- records publish time, views, likes, and comments when YouTube exposes them;
- creates a root index, per-channel index, per-video HTML, and `videos.csv`;
- keeps no-caption videos playable in the archive;
- supports timestamp clicks that seek the embedded YouTube player;
- uses localhost HTTP because YouTube embeds are unreliable under `file://`;
- does not download video files.

## AI caption fallback

When the user enables AI fallback, use the product's Groq or OpenAI Whisper provider. Both are multilingual Whisper-family services and support Chinese, English, and many other languages. Audio is temporary: extract a low-bitrate audio stream, use adaptive/silence-aware chunks, recognize chunks concurrently, merge timestamped cues, and delete temporary audio after success or failure. Never print or store API keys in archives or logs.

AI fallback may incur provider charges. Do not enable it or send audio to a cloud service without the user's choice. Without a key, keep the playable no-caption page.

## Desktop product

For non-technical users, prefer the `YouTube Transcript` graphical application in `product/`:

- macOS AppKit application and universal DMG build: `product/macos/`
- Windows graphical application and Inno Setup build: `product/windows/`
- shared backend: `product/youtube_caption.py`
- regression tests: `product/test_youtube_caption.py` and `product/mvp/test_*.py`

Keep capture and packaging separate. Do not regenerate applications during an archive run. Before publishing, run the regression tests, rebuild rather than reuse a stale backend, verify the macOS DMG by mounting it read-only, and let the Windows GitHub Actions workflow compile and smoke-test the installer on Windows.

## Defaults and recovery

- default batch: 100; suggest 50 after rate limiting;
- default delay: 2 seconds;
- Chinese-user timezone: `Asia/Shanghai` unless requested otherwise;
- caption preferences: `zh-Hans,zh-Hant,zh.*,en.*,en`;
- failed videos go to the retry queue and are tried first next time;
- a repeated run for the same channel continues from saved state.

Use `assets/channels.example.json` for multi-channel configuration. Never include API keys, cookies, generated archives, build caches, or user-specific absolute paths in a shared skill or release.
