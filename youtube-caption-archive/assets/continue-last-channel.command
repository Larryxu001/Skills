#!/bin/zsh
set -u
ROOT_DIR="${0:A:h}"

cd "$ROOT_DIR" || exit 1
python3 "$ROOT_DIR/youtube_caption.py" --resume-last --output "$ROOT_DIR/archive" --open-after
STATUS=$?
echo
echo "按任意键关闭窗口。"
read -k 1
exit "$STATUS"
