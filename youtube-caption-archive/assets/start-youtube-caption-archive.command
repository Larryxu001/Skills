#!/bin/zsh
set -u
ROOT_DIR="${0:A:h}"

cd "$ROOT_DIR" || exit 1
python3 "$ROOT_DIR/youtube_caption.py" --interactive --output "$ROOT_DIR/archive" --open-after
STATUS=$?
echo
echo "任务结束，10 秒后自动关闭窗口。"
sleep 10
exit "$STATUS"
