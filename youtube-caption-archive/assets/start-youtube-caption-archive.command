#!/bin/zsh
set -u
ROOT_DIR="${0:A:h}"

cd "$ROOT_DIR" || exit 1

echo "YouTube Caption Archive"
echo
echo "请粘贴 YouTube 博主主页链接，例如：https://www.youtube.com/@AlanChen"
read "CHANNEL_URL?频道链接："

if [ -z "$CHANNEL_URL" ]; then
  echo "没有输入频道链接，已取消。"
  echo "按任意键关闭窗口。"
  read -k 1
  exit 1
fi

echo
echo "每次最多处理多少条新视频？直接回车默认 50。频道很大时建议 50 或 100。"
read "BATCH_SIZE?本次数量："
if [ -z "$BATCH_SIZE" ]; then
  BATCH_SIZE=50
fi

echo
echo "开始抓取。不会下载视频文件，只会生成 HTML 和 CSV。"
echo
python3 "$ROOT_DIR/youtube_caption.py" --channel "$CHANNEL_URL" --output "$ROOT_DIR/archive" --batch-size "$BATCH_SIZE"
STATUS=$?

echo
if [ "$STATUS" -eq 0 ]; then
  echo "抓取完成，正在自动打开结果……"
  python3 "$ROOT_DIR/youtube_caption.py" --open --output "$ROOT_DIR/archive"
else
  echo "抓取过程中出现错误，请保留此窗口中的信息。"
fi
echo
echo "按任意键关闭窗口。"
read -k 1
exit "$STATUS"
