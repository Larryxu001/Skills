@echo off
setlocal
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%" || exit /b 1
echo 正在读取 channels.json 并增量更新频道字幕……
echo.
py -3 "%ROOT_DIR%\youtube_caption.py" --config "%ROOT_DIR%\channels.json" --output "%ROOT_DIR%"
if errorlevel 1 python "%ROOT_DIR%\youtube_caption.py" --config "%ROOT_DIR%\channels.json" --output "%ROOT_DIR%"
echo.
echo 更新完成。已处理的视频会自动跳过。
pause
