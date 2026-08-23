#!/bin/zsh
set -u
ROOT_DIR="${0:A:h}"

cd "$ROOT_DIR" || exit 1
echo "正在读取 channels.json 并增量更新频道字幕……"
echo
python3 "$ROOT_DIR/youtube_caption.py" \
  --config "$ROOT_DIR/channels.json" \
  --output "$ROOT_DIR"
STATUS=$?

echo
if [ "$STATUS" -eq 0 ]; then
  echo "更新完成。已处理的视频会自动跳过。"
else
  echo "更新过程中出现错误，请保留此窗口中的信息。"
fi
echo "按任意键关闭窗口。"
read -k 1
exit "$STATUS"
