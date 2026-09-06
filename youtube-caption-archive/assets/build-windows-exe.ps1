$ErrorActionPreference = "Stop"

Write-Host "Building YouTube Caption Archive Windows EXE..."

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
  throw "Python launcher 'py' not found. Please install Python 3 first."
}

py -3 -m pip install --upgrade pyinstaller

py -3 -m PyInstaller `
  --onefile `
  --name "YouTube Caption Archive" `
  --console `
  "youtube_caption.py"

Write-Host ""
Write-Host "Done. EXE path:"
Write-Host "dist\\YouTube Caption Archive.exe"
Write-Host ""
Write-Host "Note: yt-dlp still needs to be installed on the user's machine unless you add it to the package separately."
