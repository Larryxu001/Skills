# Manages the list of sites that a PAC file sends through an SSH SOCKS tunnel.
# ASCII only, so Windows PowerShell 5.1 reads it correctly without a BOM.
#
#   site-route.ps1 list
#   site-route.ps1 test   -Domain example.com
#   site-route.ps1 add    -Domain example.com,examplecdn.com
#   site-route.ps1 remove -Domain example.com
#   site-route.ps1 reload
#   site-route.ps1 verify -Domain example.com
param(
  [Parameter(Mandatory = $true, Position = 0)]
  [ValidateSet('list', 'test', 'add', 'remove', 'reload', 'verify')]
  [string]$Action,
  [string[]]$Domain,
  [string]$TunnelScript = "$env:USERPROFILE\bin\oracle-tunnel.ps1",
  [string]$Keepalive = 'oracle-tunnel-keepalive.cmd',
  [int]$SocksPort = 1081,
  [string]$PacUrl = 'http://localhost:1082/proxy.pac',
  [int]$WaitSeconds = 50
)
$ErrorActionPreference = 'Stop'
$listPattern = '(?s)(var viaOracle = \[)(.*?)(\];)'

function Stop-WithError($Message) { Write-Host "ERROR: $Message"; exit 1 }

# "https://www.example.com/path" -> "example.com". Only plain host names get through, because
# the value is written into JavaScript.
function ConvertTo-HostName($Text) {
  $h = $Text.Trim().ToLowerInvariant() -replace '^[a-z]+://', '' -replace '[/:?#].*$', '' -replace '^www\.', ''
  if ($h -notmatch '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$') { Stop-WithError "not a domain: $Text" }
  $h
}

function Get-SiteList($Text) {
  $m = [regex]::Match($Text, $listPattern)
  if (-not $m.Success) { Stop-WithError "no 'var viaOracle = [...]' list found" }
  @([regex]::Matches($m.Groups[2].Value, '"([^"]+)"') | ForEach-Object { $_.Groups[1].Value })
}

function Set-SiteList($Sites) {
  $old = [IO.File]::ReadAllText($TunnelScript)
  $bytes = [IO.File]::ReadAllBytes($TunnelScript)
  $bom = $bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191
  $nl = if ($old.Contains("`r`n")) { "`r`n" } else { "`n" }
  $rows = for ($i = 0; $i -lt $Sites.Count; $i += 4) {
    (@($Sites[$i..([Math]::Min($i + 3, $Sites.Count - 1))]) | ForEach-Object { '"' + $_ + '"' }) -join ', '
  }
  $m = [regex]::Match($old, $listPattern)
  $new = $old.Substring(0, $m.Groups[2].Index) + ($rows -join (",$nl" + (' ' * 19))) + $old.Substring($m.Groups[3].Index)
  $errors = $null
  [void][System.Management.Automation.Language.Parser]::ParseInput($new, [ref]$null, [ref]$errors)
  if ($errors) { Stop-WithError 'the edited script would not parse; nothing was changed' }
  Copy-Item $TunnelScript "$TunnelScript.bak" -Force
  [IO.File]::WriteAllText($TunnelScript, $new, (New-Object Text.UTF8Encoding($bom)))
}

function Get-LivePac {
  $raw = & curl.exe -s --noproxy '*' -m 5 $PacUrl
  if ($LASTEXITCODE -ne 0) { return $null }
  $raw -join "`n"
}

function Test-Port($Port) {
  $c = New-Object Net.Sockets.TcpClient
  try { $c.Connect('127.0.0.1', $Port); $true } catch { $false } finally { $c.Close() }
}

function Get-CurlResult([string]$Site, [string[]]$Route) {
  $out = & curl.exe -s -o NUL -m 20 -w '%{http_code}' @Route "https://$Site/"
  [pscustomobject]@{ Exit = $LASTEXITCODE; Http = $out }
}

if (-not (Test-Path $TunnelScript)) { Stop-WithError "tunnel script not found: $TunnelScript" }
# With "powershell -File" a comma list arrives as one string, so split it here.
$names = @($Domain | Where-Object { $_ } | ForEach-Object { $_ -split ',' } | Where-Object { $_.Trim() } |
  ForEach-Object { ConvertTo-HostName $_ } | Select-Object -Unique)
if ($Action -in 'test', 'add', 'remove', 'verify' -and -not $names) { Stop-WithError "-Domain is required for $Action" }

switch ($Action) {
  'list' { Get-SiteList ([IO.File]::ReadAllText($TunnelScript)) }

  'test' {
    foreach ($n in $names) {
      $a = Get-CurlResult $n @('--noproxy', '*')
      $b = Get-CurlResult $n @('-x', "socks5h://127.0.0.1:$SocksPort")
      Write-Host ("{0}: direct exit={1} http={2} | tunnel exit={3} http={4}" -f $n, $a.Exit, $a.Http, $b.Exit, $b.Http)
    }
  }

  'add' {
    $sites = @(Get-SiteList ([IO.File]::ReadAllText($TunnelScript))); $added = @()
    foreach ($n in $names) {
      $by = $sites | Where-Object { $n -eq $_ -or $n.EndsWith(".$_") } | Select-Object -First 1
      if ($by) { Write-Host "skip $n (already covered by $by)" } else { $sites += $n; $added += $n }
    }
    if ($added) { Set-SiteList $sites; Write-Host "added: $($added -join ', '). Run reload next." } else { Write-Host 'nothing to add' }
  }

  'remove' {
    $sites = @(Get-SiteList ([IO.File]::ReadAllText($TunnelScript)))
    $gone = @($names | Where-Object { $sites -contains $_ })
    $names | Where-Object { $sites -notcontains $_ } | ForEach-Object { Write-Host "skip $_ (not in the list)" }
    if (-not $gone) { Write-Host 'nothing to remove'; break }
    $left = @($sites | Where-Object { $gone -notcontains $_ })
    if (-not $left) { Stop-WithError 'refusing to empty the list' }
    Set-SiteList $left; Write-Host "removed: $($gone -join ', '). Run reload next."
  }

  'reload' {
    $all = Get-CimInstance Win32_Process
    $leaf = [regex]::Escape((Split-Path $TunnelScript -Leaf))
    $keep = @($all | Where-Object { $_.Name -eq 'cmd.exe' -and $_.CommandLine -match [regex]::Escape($Keepalive) } | ForEach-Object { $_.ProcessId })
    $tun = @($all | Where-Object { $_.Name -eq 'powershell.exe' -and $_.CommandLine -match "-File\s+`"?[^`"]*$leaf" -and $keep -contains $_.ParentProcessId })
    # Without the keepalive loop nothing would start the tunnel again after it is stopped.
    if ($tun.Count -ne 1) { Stop-WithError "expected 1 tunnel process under $Keepalive, found $($tun.Count); nothing was stopped" }
    & taskkill.exe /T /F /PID $tun[0].ProcessId | Out-Null
    if ($LASTEXITCODE -ne 0) { Stop-WithError "could not stop process $($tun[0].ProcessId)" }
    $want = (Get-SiteList ([IO.File]::ReadAllText($TunnelScript))) -join ','
    $end = (Get-Date).AddSeconds($WaitSeconds)
    while ((Get-Date) -lt $end) {
      Start-Sleep -Seconds 2
      $pac = Get-LivePac
      if ($pac -and ((Get-SiteList $pac) -join ',') -eq $want -and (Test-Port $SocksPort)) { Write-Host 'reloaded: PAC is current and the tunnel is up'; exit 0 }
    }
    Stop-WithError "tunnel not ready after $WaitSeconds s"
  }

  'verify' {
    $pac = Get-LivePac
    if (-not $pac) { Stop-WithError "PAC server does not answer: $PacUrl" }
    $live = Get-SiteList $pac; $bad = 0
    foreach ($n in $names) {
      $in = [bool]($live | Where-Object { $n -eq $_ -or $n.EndsWith(".$_") })
      $r = Get-CurlResult $n @('-x', "socks5h://127.0.0.1:$SocksPort")
      if (-not $in -or $r.Exit -ne 0) { $bad++ }
      Write-Host ("{0}: in live PAC={1} | tunnel exit={2} http={3}" -f $n, $in, $r.Exit, $r.Http)
    }
    if ($bad) { exit 1 }
  }
}
