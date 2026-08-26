@echo off
setlocal
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%" || exit /b 1
py -3 "%ROOT_DIR%\youtube_caption.py" --interactive --output "%ROOT_DIR%\archive" --open-after
if errorlevel 1 python "%ROOT_DIR%\youtube_caption.py" --interactive --output "%ROOT_DIR%\archive" --open-after
echo.
pause
