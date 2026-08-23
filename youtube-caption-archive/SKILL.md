---
name: youtube-caption-archive
description: Build or maintain a local YouTube channel caption archive that generates per-channel HTML indexes, embedded YouTube playback, timestamped transcripts, and playable no-caption pages without downloading video files.
metadata:
  short-description: Archive YouTube captions into local playable HTML
---

# YouTube Caption Archive

Use this skill when the user wants to collect YouTube channel captions, generate local HTML pages for watching videos alongside transcripts, or maintain the existing `/Users/larryxu/Documents/Youtube Caption` workflow.

## What The Tool Does

The bundled script `scripts/youtube_caption.py`:

- Reads a `channels.json` file containing YouTube channel URLs.
- Normalizes channel homepages like `https://www.youtube.com/@handle` to the `/videos` tab.
- Prefers YouTube human subtitles, then YouTube automatic captions.
- Generates one folder per channel with `index.html`, one HTML page per video, and a `.caption-archive.json` state file.
- Embeds the YouTube player over `localhost` and uses the YouTube IFrame API for timestamp seeking.
- Generates playable HTML pages even when a video has no captions; the transcript side says no captions are available.
- Displays publish time in the configured timezone when YouTube metadata provides timestamps.
- Processes only unarchived videos, with configurable `batch_size` and `delay_seconds`.
- Creates a per-channel `.command` launcher for viewing existing results.

The tool does not permanently download YouTube videos, audio, SRT, VTT, or TXT files.

## Use It In A Workspace

For a fresh archive folder, copy these files into the user's chosen output directory:

- `scripts/youtube_caption.py`
- `assets/channels.example.json` as `channels.json`
- `assets/update-youtube-captions.command` as `更新频道字幕.command` on macOS

Then make the launchers executable:

```bash
chmod +x youtube_caption.py "更新频道字幕.command"
```

The expected macOS dependency is:

```bash
brew install yt-dlp ffmpeg
```

`ffmpeg` is kept as a useful prerequisite for future ASR/audio workflows, although the current caption-only script primarily depends on `yt-dlp` and Python standard library modules.

## Configure Channels

Use this shape:

```json
{
  "channels": [
    {
      "url": "https://www.youtube.com/@handle",
      "batch_size": 50,
      "delay_seconds": 2,
      "timezone": "Asia/Shanghai",
      "languages": ["zh-Hans", "zh-Hant", "zh.*", "en.*", "en"]
    }
  ]
}
```

`name` is optional. If present, it controls the local folder name. If absent, the script reads the channel name from YouTube metadata.

`batch_size` means "this run's maximum number of not-yet-archived videos", not the first N playlist items. Re-running continues further into older videos because archived IDs are skipped.

## Run

For normal updates:

```bash
python3 youtube_caption.py --config channels.json --output .
```

For a small test batch:

```bash
python3 youtube_caption.py --config channels.json --output . --limit 3
```

For previously no-caption videos after the creator may have added subtitles:

```bash
python3 youtube_caption.py --config channels.json --output . --retry-missing
```

On macOS, the top-level `更新频道字幕.command` runs the normal update command. Per-channel `打开 <channel> 字幕.command` launchers only open existing results through a local HTTP server; they do not update or fetch metadata.

## Important Constraints

Local `file://` pages cannot reliably embed YouTube playback because YouTube requires an HTTP referer for embedded players. Keep the local `http://127.0.0.1:8765/` viewer flow unless the user chooses hosted HTTPS output.

If YouTube returns "Sign in to confirm you're not a bot", do not intensify request volume. Recommend waiting, increasing `delay_seconds`, reducing `batch_size`, or adding a future cookie-supported mode only with the user's explicit approval.

If the user asks for transcripts for videos without YouTube captions, explain that this skill currently creates playable no-caption pages. ASR requires a separate local Whisper or cloud transcription extension.
