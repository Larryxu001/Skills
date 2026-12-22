# Windows side: sets up the tunnel, the PAC server and the browser setting. No admin rights needed.
# ASCII only, so Windows PowerShell 5.1 reads it correctly without a BOM.
#
#   setup-client.ps1 install -HostName 203.0.113.10 -KeyFile ~\.ssh\oracle_ed25519
#   setup-client.ps1 install -HostName ssh.example.com -KeyFile ... -Cloudflared C:\path\cloudflared.exe
#   setup-client.ps1 install -Alias myserver         (alias already works in ~\.ssh\config)
#   setup-client.ps1 start      start the tunnel now
#   setup-client.ps1 enable     start at logon and point Windows at the PAC file
#   setup-client.ps1 status
#   setup-client.ps1 disable    undo enable; files stay
param(
  [Parameter(Mandatory = $true, Position = 0)]
  [ValidateSet('install', 'start', 'enable', 'status', 'disable')]
  [string]$Action,
  [string]$Alias = 'oracle',
  [string]$HostName, [string]$User = 'ubuntu', [string]$KeyFile, [string]$Cloudflared,
  [string]$DefaultRoute = 'DIRECT',
  [int]$SocksPort = 1081, [int]$HttpPort = 1083, [int]$PacPort = 1082,
  [string]$InstallDir = "$env:USERPROFILE\bin",
  [string]$SshConfig = "$env:USERPROFILE\.ssh\config",
  [string]$StartupDir = [Environment]::GetFolderPath('Startup'),
  [string]$RegPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'
)
$ErrorActionPreference = 'Stop'
$tunnel = "$InstallDir\oracle-tunnel.ps1"
$keep = "$InstallDir\oracle-tunnel-keepalive.cmd"
$launch = "$InstallDir\oracle-tunnel-start.cmd"
$logon = "$StartupDir\OracleTunnel.cmd"
$before = "$InstallDir\oracle-tunnel-previous-pac.txt"
$utf8 = New-Object Text.UTF8Encoding($false)

function Stop-WithError($Message) { Write-Host "ERROR: $Message"; exit 1 }
function Test-Port($Port) {
  $c = New-Object Net.Sockets.TcpClient
  try { $c.Connect('127.0.0.1', $Port); $true } catch { $false } finally { $c.Close() }
}
function Get-Ssh {
  # Git's ssh first: it is newer than the one in many Windows builds.
  $git = @("$env:LOCALAPPDATA\Programs\Git\usr\bin\ssh.exe", "$env:ProgramFiles\Git\usr\bin\ssh.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($git) { return $git }
  $win = Get-Command ssh.exe -ErrorAction SilentlyContinue
  if (-not $win) { Stop-WithError 'ssh.exe not found; install Git for Windows' }
  $win.Source
}
function Get-Pac { (Get-ItemProperty $RegPath).PSObject.Properties['AutoConfigURL'].Value }
# Tell running programs that the proxy settings changed.
function Send-ProxyChange {
  $t = Add-Type -PassThru -Namespace Route -Name WinInet -MemberDefinition '[DllImport("wininet.dll")] public static extern bool InternetSetOption(IntPtr h, int o, IntPtr b, int l);'
  [void]$t::InternetSetOption([IntPtr]::Zero, 39, [IntPtr]::Zero, 0); [void]$t::InternetSetOption([IntPtr]::Zero, 37, [IntPtr]::Zero, 0)
}

switch ($Action) {
  'install' {
    if (Test-Path $tunnel) { Stop-WithError "$tunnel already exists; nothing was changed. Use site-route.ps1 to change the sites." }
    if ($Alias -notmatch '^[A-Za-z0-9][A-Za-z0-9._-]*$') { Stop-WithError "bad alias: $Alias" }
    if ($DefaultRoute -match '["\\\r\n]') { Stop-WithError 'bad default route' }
    foreach ($p in $SocksPort, $HttpPort, $PacPort) { if (Test-Port $p) { Stop-WithError "port $p is already in use" } }
    $ssh = Get-Ssh
    if ($HostName) {
      if ($HostName -notmatch '^[A-Za-z0-9.:-]+$' -or $User -notmatch '^[A-Za-z0-9._-]+$') { Stop-WithError 'bad host name or user' }
      if (-not $KeyFile -or -not (Test-Path $KeyFile)) { Stop-WithError "private key not found: $KeyFile" }
      if ($Cloudflared -and -not (Test-Path $Cloudflared)) { Stop-WithError "cloudflared not found: $Cloudflared" }
      $text = if (Test-Path $SshConfig) { [IO.File]::ReadAllText($SshConfig) } else { '' }
      if ($text -match "(?im)^\s*Host\s+(.*\s)?$([regex]::Escape($Alias))(\s|$)") { Stop-WithError "'$Alias' is already in $SshConfig; choose another -Alias, or leave out -HostName to use it" }
      $rows = @("Host $Alias", "  HostName $HostName", "  User $User", "  IdentityFile `"$((Resolve-Path $KeyFile).Path -replace '\\', '/')`"", '  IdentitiesOnly yes', '  ServerAliveInterval 30')
      if ($Cloudflared) { $rows += "  ProxyCommand `"$((Resolve-Path $Cloudflared).Path -replace '\\', '/')`" access ssh --hostname %h" }
      New-Item -ItemType Directory -Force (Split-Path $SshConfig) | Out-Null
      if ($text) { Copy-Item $SshConfig "$SshConfig.bak" -Force; if (-not $text.EndsWith("`n")) { $text += "`n" }; $text += "`n" }
      [IO.File]::WriteAllText($SshConfig, $text + ($rows -join "`n") + "`n", $utf8)
      Write-Host "added '$Alias' to $SshConfig"
    }
    New-Item -ItemType Directory -Force $InstallDir | Out-Null
    $t = [IO.File]::ReadAllText("$PSScriptRoot\..\assets\oracle-tunnel.template.ps1")
    $v = @{ SOCKS = $SocksPort; HTTP = $HttpPort; PAC = $PacPort; DEFAULT = $DefaultRoute; SSH = $ssh.Replace("'", "''"); ALIAS = $Alias }
    foreach ($k in $v.Keys) { $t = $t.Replace("@@$k@@", [string]$v[$k]) }
    [IO.File]::WriteAllText($tunnel, $t, $utf8)
    # %~dp0 keeps non-ASCII user names out of the .cmd files.
    [IO.File]::WriteAllText($keep, "@echo off`r`nrem Keeps oracle-tunnel.ps1 running: if it exits, start it again after 10 s.`r`n:loop`r`npowershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"%~dp0oracle-tunnel.ps1`"`r`nping -n 11 127.0.0.1 >nul`r`ngoto loop`r`n", $utf8)
    [IO.File]::WriteAllText($launch, "@powershell.exe -NoProfile -WindowStyle Hidden -Command `"Start-Process -FilePath '%~dp0oracle-tunnel-keepalive.cmd' -WindowStyle Hidden`"`r`n", $utf8)
    Write-Host "installed in $InstallDir"
    Write-Host "next: run  ssh $Alias  once by hand and check the server fingerprint, then: setup-client.ps1 start"
  }

  'start' {
    if (-not (Test-Path $launch)) { Stop-WithError 'run install first' }
    if (Test-Port $PacPort) { Write-Host 'already running'; exit 0 }
    # Through Explorer, like a double click, so the tunnel outlives the window that started it.
    Start-Process explorer.exe -ArgumentList "`"$launch`""
    $end = (Get-Date).AddSeconds(50)
    while ((Get-Date) -lt $end) { Start-Sleep -Seconds 2; if ((Test-Port $PacPort) -and (Test-Port $SocksPort)) { Write-Host 'started: PAC server and tunnel are up'; exit 0 } }
    Stop-WithError "not ready after 50 s. PAC server: $(Test-Port $PacPort), tunnel: $(Test-Port $SocksPort). See $InstallDir\oracle-tunnel.log, and check that ssh works without a password."
  }

  'enable' {
    if (-not (Test-Port $PacPort)) { Stop-WithError 'the PAC server is not running; run start first' }
    $url = "http://localhost:$PacPort/proxy.pac"; $old = Get-Pac
    if ($old -ne $url) { [IO.File]::WriteAllText($before, [string]$old, $utf8) }
    [IO.File]::WriteAllText($logon, "@call `"$launch`"`r`n", [Text.Encoding]::Default)
    Set-ItemProperty $RegPath AutoConfigURL $url
    Send-ProxyChange
    Write-Host "enabled: starts at logon; AutoConfigURL = $url (before: '$old')"
  }

  'disable' {
    $old = if (Test-Path $before) { [IO.File]::ReadAllText($before) } else { '' }
    if ((Get-Pac) -eq "http://localhost:$PacPort/proxy.pac") {
      if ($old) { Set-ItemProperty $RegPath AutoConfigURL $old } else { Remove-ItemProperty $RegPath AutoConfigURL }
      Send-ProxyChange
    }
    if (Test-Path $logon) { Remove-Item $logon }
    Write-Host "disabled: AutoConfigURL = '$(Get-Pac)'; no longer starts at logon. The tunnel runs until you sign out."
  }

  'status' {
    Write-Host "tunnel script: $(Test-Path $tunnel)"
    Write-Host "PAC server ${PacPort}: $(Test-Port $PacPort)"
    Write-Host "SOCKS ${SocksPort}: $(Test-Port $SocksPort)"
    Write-Host "HTTP ${HttpPort}: $(Test-Port $HttpPort)"
    Write-Host "starts at logon: $(Test-Path $logon)"
    Write-Host "AutoConfigURL: $(Get-Pac)"
    foreach ($x in @(@('direct', '--noproxy', '*'), @('socks', '-x', "socks5h://127.0.0.1:$SocksPort"), @('http', '-x', "http://127.0.0.1:$HttpPort"))) {
      $o = & curl.exe -s -m 15 $x[1] $x[2] https://www.cloudflare.com/cdn-cgi/trace
      $loc = ($o | Where-Object { $_ -like 'loc=*' }) -replace 'loc=', ''
      Write-Host "exit country via $($x[0]): $(if ($loc) { $loc } else { 'failed' })"
    }
  }
}
