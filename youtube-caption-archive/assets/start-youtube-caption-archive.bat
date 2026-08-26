@echo off
setlocal
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%" || exit /b 1

echo YouTube Caption Archive
echo.
set /p CHANNEL_URL=请粘贴 YouTube 博主主页链接，例如 https://www.youtube.com/@AlanChen ：
if "%CHANNEL_URL%"=="" (
  echo 没有输入频道链接，已取消。
  pause
  exit /b 1
)

echo.
set /p BATCH_SIZE=每次最多处理多少条新视频？直接回车默认 50 ：
if "%BATCH_SIZE%"=="" set "BATCH_SIZE=50"

echo.
echo 开始抓取。不会下载视频文件，只会生成 HTML 和 CSV。
echo.
py -3 "%ROOT_DIR%\youtube_caption.py" --channel "%CHANNEL_URL%" --output "%ROOT_DIR%\archive" --batch-size "%BATCH_SIZE%"
if errorlevel 1 python "%ROOT_DIR%\youtube_caption.py" --channel "%CHANNEL_URL%" --output "%ROOT_DIR%\archive" --batch-size "%BATCH_SIZE%"

echo.
echo 完成后可打开 archive 文件夹里的：打开字幕档案.bat
pause
