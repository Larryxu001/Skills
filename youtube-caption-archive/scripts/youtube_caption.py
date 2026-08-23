#!/usr/bin/env python3
"""Minimal YouTube channel caption-to-HTML archiver."""

import argparse
import html
import json
import re
import subprocess
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def run_json(args):
    command = ["yt-dlp", "--quiet", "--no-warnings", *args]
    try:
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        return json.loads(result.stdout)
    except FileNotFoundError:
        raise SystemExit("找不到 yt-dlp。请先运行：brew install yt-dlp")
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        detail = getattr(exc, "stderr", "") or str(exc)
        raise RuntimeError(detail.strip()) from exc


def safe_name(value):
    value = re.sub(r"[/:*?\"<>|]", "_", value).strip(" .")
    return value[:100] or "未命名频道"


def normalize_channel_url(url):
    """Turn a YouTube channel homepage URL into its Videos-tab URL."""
    value = str(url).strip()
    parsed = urllib.parse.urlsplit(value)
    host = parsed.netloc.lower().split(":", 1)[0]
    path = parsed.path.rstrip("/")
    parts = [part for part in path.split("/") if part]
    is_youtube = host in {"youtube.com", "www.youtube.com", "m.youtube.com"}
    is_channel_root = is_youtube and (
        (len(parts) == 1 and parts[0].startswith("@")) or
        (len(parts) == 2 and parts[0] in {"channel", "c", "user"})
    )
    if is_channel_root:
        path += "/videos"
        return urllib.parse.urlunsplit((parsed.scheme or "https", parsed.netloc, path, parsed.query, ""))
    return value


def timestamp(seconds):
    seconds = int(float(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def published_at(info, timezone_name="Asia/Shanghai"):
    value = info.get("release_timestamp") or info.get("timestamp")
    if value is not None:
        try:
            return datetime.fromtimestamp(float(value), ZoneInfo(timezone_name)).strftime("%Y-%m-%d %H:%M")
        except (ValueError, TypeError, OverflowError):
            pass
    date = info.get("upload_date") or info.get("release_date") or ""
    if len(date) == 8 and date.isdigit():
        date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
    return f"{date}（具体时间暂不可用）" if date else "未知"


def choose_track(info, languages):
    # Human subtitles always win over automatic captions.
    for source_name, source in (("YouTube 人工字幕", info.get("subtitles") or {}),
                                ("YouTube 自动字幕", info.get("automatic_captions") or {})):
        for wanted in languages:
            candidates = []
            if wanted.endswith(".*"):
                prefix = wanted[:-2].lower()
                candidates = [key for key in source if key.lower().startswith(prefix)]
            elif wanted in source:
                candidates = [wanted]
            for language in candidates:
                formats = source[language]
                track = next((item for item in formats if item.get("ext") == "json3"), None)
                if track and track.get("url"):
                    return source_name, language, track["url"]
    return None


def fetch_segments(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.load(response)
    segments = []
    for event in data.get("events", []):
        parts = event.get("segs") or []
        text = "".join(part.get("utf8", "") for part in parts).replace("\n", " ").strip()
        if text and text != "[音乐]":
            segments.append((event.get("tStartMs", 0) / 1000, text))
    return segments


STYLE = """
:root{color-scheme:light dark;--bg:#f5f5f7;--card:#fff;--text:#171717;--muted:#666;--line:#ddd;--accent:#c00}
@media(prefers-color-scheme:dark){:root{--bg:#111;--card:#1c1c1e;--text:#f5f5f7;--muted:#aaa;--line:#333}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
main{max-width:1500px;margin:auto;padding:24px}.meta{color:var(--muted);margin-bottom:20px}.meta a{color:inherit}.layout{display:grid;grid-template-columns:minmax(360px,1.25fr) minmax(320px,1fr);gap:20px;align-items:start}
.video{position:sticky;top:20px}.player{position:relative;padding-top:56.25%;background:#000}.player iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.transcript,.list{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 18px}.transcript{max-height:calc(100vh - 40px);overflow:auto}.line{display:grid;grid-template-columns:68px 1fr;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
.time{border:0;background:none;color:var(--accent);font:inherit;font-variant-numeric:tabular-nums;cursor:pointer;text-align:left;padding:0}.source{color:var(--muted);font-size:14px}.empty{color:var(--muted);padding:28px 0}.list a{color:var(--text);text-decoration:none}.list li{padding:10px 0;border-bottom:1px solid var(--line)}
@media(max-width:850px){main{padding:14px}.layout{grid-template-columns:1fr}.video{position:static}.transcript{max-height:none}}
"""


def video_html(info, channel, source, language, segments):
    video_id = info["id"]
    title = html.escape(info.get("title") or video_id)
    uploader = html.escape(channel)
    publish_time = info.get("published_at") or published_at(info)
    url = f"https://www.youtube.com/watch?v={video_id}"
    rows = "\n".join(
        f'<div class="line"><button class="time" onclick="seek({int(sec)})">{timestamp(sec)}</button><div>{html.escape(text)}</div></div>'
        for sec, text in segments
    )
    if not rows:
        rows = '<p class="empty">此视频目前没有 YouTube 字幕，但仍可在左侧正常观看。</p>'
    language_meta = f" · 语言：{html.escape(language)}" if language else ""
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{STYLE}</style></head>
<body><main><h1>{title}</h1><div class="meta">{uploader} · 发布时间（北京时间）：{html.escape(publish_time)} · <a href="{url}" target="_blank" rel="noopener">YouTube 原始链接</a></div>
<div class="layout"><section class="video"><div class="player"><div id="player"></div></div></section>
<section class="transcript"><div class="source">字幕来源：{html.escape(source)}{language_meta}</div>{rows}</section></div></main>
<script src="https://www.youtube.com/iframe_api"></script><script>
let player, pendingSeek=null;
function onYouTubeIframeAPIReady(){{
  const vars={{playsinline:1}};
  if(location.protocol==='http:'||location.protocol==='https:') vars.origin=location.origin;
  player=new YT.Player('player',{{videoId:'{video_id}',playerVars:vars,events:{{onReady(){{
    if(pendingSeek!==null){{const s=pendingSeek;pendingSeek=null;seek(s);}}
  }}}}}});
}}
function seek(s){{
  if(player&&typeof player.seekTo==='function'){{player.seekTo(s,true);player.playVideo();}}
  else pendingSeek=s;
  document.querySelector('.video').scrollIntoView({{behavior:'smooth',block:'start'}});
}}
</script></body></html>"""


def write_index(folder, channel, records):
    items = []
    for record in sorted(records, key=lambda row: row.get("date", ""), reverse=True):
        if record.get("file"):
            publish_time = record.get("published_at") or (f'{record.get("date")}（具体时间暂不可用）' if record.get("date") else "未知")
            items.append(f'<li><a href="{html.escape(record["file"])}"><strong>{html.escape(record["title"])}</strong></a><br><span class="source">发布时间（北京时间）：{html.escape(publish_time)} · {html.escape(record.get("source", ""))}</span></li>')
    body = "\n".join(items) or "<p>尚无已生成字幕页面的视频。</p>"
    page = f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(channel)}</title><style>{STYLE}</style></head><body><main><h1>{html.escape(channel)}</h1><div class="list"><ol>{body}</ol></div></main></body></html>'
    (folder / "index.html").write_text(page, encoding="utf-8")


def write_launcher(root, folder, channel):
    """Create a Finder-friendly launcher that opens this channel over localhost."""
    launcher = folder / f"打开 {safe_name(channel)} 字幕.command"
    relative_url = urllib.parse.quote(folder.name) + "/index.html"
    content = f'''#!/bin/zsh
set -u
CHANNEL_DIR="${{0:A:h}}"
ROOT_DIR="${{CHANNEL_DIR:h}}"
PORT=8765
URL="http://127.0.0.1:${{PORT}}/{relative_url}"

if /usr/sbin/lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  /usr/bin/open "$URL"
  exit 0
fi

cd "$ROOT_DIR" || exit 1
echo "正在打开：{channel}"
echo "观看期间请保留此窗口；结束时按 Control + C。"
python3 -m http.server "$PORT" --bind 127.0.0.1 &
SERVER_PID=$!
cleanup() {{ kill "$SERVER_PID" >/dev/null 2>&1 || true; }}
trap cleanup EXIT INT TERM
sleep 1
/usr/bin/open "$URL"
wait "$SERVER_PID"
'''
    launcher.write_text(content, encoding="utf-8")
    launcher.chmod(0o755)


def ensure_no_subtitle_pages(folder, channel, archive):
    """Backfill playable HTML pages for archived videos that have no captions."""
    changed = False
    for video_id, record in archive.items():
        if record.get("status") != "no_subtitles" or record.get("file"):
            continue
        date = record.get("date", "")
        filename = f"{date + '_' if date else ''}{video_id}.html"
        info = {"id": video_id, "title": record.get("title", video_id), "upload_date": date.replace("-", ""), "published_at": record.get("published_at")}
        (folder / filename).write_text(video_html(info, channel, "无字幕", "", []), encoding="utf-8")
        record.update({"source": "无字幕", "file": filename})
        changed = True
    return changed


def process_channel(root, channel_cfg, retry_missing=False, limit=None):
    channel_url = normalize_channel_url(channel_cfg["url"])
    playlist = run_json(["--flat-playlist", "--dump-single-json", channel_url])
    channel = (channel_cfg.get("name") or playlist.get("channel") or
               playlist.get("uploader") or playlist.get("title") or "未命名频道")
    folder = root / safe_name(channel)
    folder.mkdir(parents=True, exist_ok=True)
    archive_path = folder / ".caption-archive.json"
    archive = json.loads(archive_path.read_text("utf-8")) if archive_path.exists() else {}
    if ensure_no_subtitle_pages(folder, channel, archive):
        archive_path.write_text(json.dumps(archive, ensure_ascii=False, indent=2), encoding="utf-8")
    languages = channel_cfg.get("languages", ["zh-Hans", "zh-Hant", "zh.*", "en.*", "en"])
    entries = playlist.get("entries") or []
    batch_size = limit if limit is not None else channel_cfg.get("batch_size", 50)
    delay_seconds = max(0, float(channel_cfg.get("delay_seconds", 2)))
    attempted = 0
    for position, entry in enumerate(entries, 1):
        video_id = entry.get("id")
        if not video_id or (video_id in archive and not (retry_missing and archive[video_id].get("status") == "no_subtitles")):
            continue
        if batch_size and attempted >= batch_size:
            print(f"[{channel}] 本批已处理 {attempted} 条未归档视频，下次将继续更早的视频。")
            break
        attempted += 1
        print(f"[{channel}] {position}/{len(entries)} {entry.get('title', video_id)}")
        try:
            info = run_json(["--skip-download", "--dump-single-json", f"https://www.youtube.com/watch?v={video_id}"])
            publish_time = published_at(info, channel_cfg.get("timezone", "Asia/Shanghai"))
            selected = choose_track(info, languages)
            if not selected:
                date = info.get("upload_date") or ""
                display_date = f"{date[:4]}-{date[4:6]}-{date[6:]}" if len(date) == 8 else date
                filename = f"{display_date + '_' if display_date else ''}{video_id}.html"
                (folder / filename).write_text(video_html(info, channel, "无字幕", "", []), encoding="utf-8")
                archive[video_id] = {"status": "no_subtitles", "title": info.get("title", video_id), "date": display_date, "published_at": publish_time, "source": "无字幕", "file": filename}
            else:
                source, language, subtitle_url = selected
                segments = fetch_segments(subtitle_url)
                date = info.get("upload_date") or ""
                display_date = f"{date[:4]}-{date[4:6]}-{date[6:]}" if len(date) == 8 else date
                filename = f"{display_date + '_' if display_date else ''}{video_id}.html"
                (folder / filename).write_text(video_html(info, channel, source, language, segments), encoding="utf-8")
                archive[video_id] = {"status": "done", "title": info.get("title", video_id), "date": display_date, "published_at": publish_time, "source": source, "file": filename}
        except Exception as exc:
            print(f"  跳过（稍后可重试）：{exc}", file=sys.stderr)
            if delay_seconds:
                time.sleep(delay_seconds)
            continue
        archive_path.write_text(json.dumps(archive, ensure_ascii=False, indent=2), encoding="utf-8")
        if delay_seconds:
            time.sleep(delay_seconds)
    write_index(folder, channel, list(archive.values()))
    write_launcher(root, folder, channel)


def main():
    parser = argparse.ArgumentParser(description="批量把 YouTube 频道字幕整理为 HTML")
    parser.add_argument("--config", default="channels.json")
    parser.add_argument("--output", default=".")
    parser.add_argument("--limit", type=int, help="本次每个频道最多处理 N 条未归档视频")
    parser.add_argument("--retry-missing", action="store_true", help="重新检查之前无字幕的视频")
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    root = Path(args.output).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    for channel in config.get("channels", []):
        process_channel(root, channel, args.retry_missing, args.limit)
    print(f"完成：{root}")


if __name__ == "__main__":
    main()
