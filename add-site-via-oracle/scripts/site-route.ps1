# Manages the lists of sites that a PAC file sends through an SSH SOCKS tunnel.
# ASCII only, so Windows PowerShell 5.1 reads it correctly without a BOM.
#
#   site-route.ps1 list
#   site-route.ps1 test   -Domain example.com
#   site-route.ps1 add    -Domain example.com,examplecdn.com
#   site-route.ps1 add    -Domain example.com -Mode subdomains   (not example.com or www itself)
#   site-route.ps1 add    -Domain mail.example.com -Mode exact   (that one host only)
#   site-route.ps1 remove -Domain example.com
#   site-route.ps1 reload
#   site-route.ps1 verify -Domain example.com
param(
  [Parameter(Mandatory = $true, Position = 0)]
  [ValidateSet('list', 'test', 'add', 'remove', 'reload', 'verify')]
  [string]$Action,
  [string[]]$Domain,
  [ValidateSet('all', 'subdomains', 'exact')]
  [string]$Mode = 'all',
  [string]$TunnelScript = "$env:USERPROFILE\bin\oracle-tunnel.ps1",
  [string]$Keepalive = 'oracle-tunnel-keepalive.cmd',
  [int]$SocksPort = 1081,
  [string]$PacUrl = 'http://localhost:1082/proxy.pac',
  [int]$WaitSeconds = 50
)
$ErrorActionPreference = 'Stop'
# The three lists in the PAC file. Older tunnel scripts use the second name.
$lists = [ordered]@{ all = 'viaOracle'; subdomains = 'subdomainsOnly|cnViaOracle'; exact = 'exactHosts|googleBlocked' }

function Stop-WithError($Message) { Write-Host "ERROR: $Message"; exit 1 }

# "https://www.example.com/path" -> "example.com". Only plain host names get through, because
# the value is written into JavaScript.
function ConvertTo-HostName($Text) {
  $h = $Text.Trim().ToLowerInvariant() -replace '^[a-z]+://', '' -replace '[/:?#].*$', '' -replace '^www\.', ''
  if ($h -notmatch '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$') { Stop-WithError "not a domain: $Text" }
  $h
}

function Find-List($Text, $Kind) { [regex]::Match($Text, "(?s)(var (?:$($lists[$Kind])) = \[)(.*?)(\];)") }

function Get-SiteList($Text, $Kind) {
  $m = Find-List $Text $Kind
  if (-not $m.Success) { if ($Kind -eq 'all') { Stop-WithError "no 'var viaOracle = [...]' list found" }; return }
  [regex]::Matches($m.Groups[2].Value, '"([^"]+)"') | ForEach-Object { $_.Groups[1].Value }
}

# One line per rule, for example "exact mail.example.com".
function Get-Rules($Text) { foreach ($k in $lists.Keys) { foreach ($x in @(Get-SiteList $Text $k)) { "$k $x" } } }

# The rule that sends a host through the tunnel, or nothing.
function Find-Rule($Text, $Name) {
  foreach ($rule in @(Get-Rules $Text)) {
    $k, $x = $rule -split ' '
    $sub = $Name.EndsWith(".$x")
    if (($k -eq 'all' -and ($Name -eq $x -or $sub)) -or ($k -eq 'exact' -and $Name -eq $x) -or
        ($k -eq 'subdomains' -and $sub -and $Name -ne "www.$x")) { return $rule }
  }
}

function Set-SiteList($Kind, $Sites) {
  $Sites = @($Sites | Where-Object { $_ })
  $old = [IO.File]::ReadAllText($TunnelScript)
  $bytes = [IO.File]::ReadAllBytes($TunnelScript)
  $bom = $bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191
  $nl = if ($old.Contains("`r`n")) { "`r`n" } else { "`n" }
  $rows = for ($i = 0; $i -lt $Sites.Count; $i += 4) {
    (@($Sites[$i..([Math]::Min($i + 3, $Sites.Count - 1))]) | ForEach-Object { '"' + $_ + '"' }) -join ', '
  }
  $m = Find-List $old $Kind
  if (-not $m.Success) { Stop-WithError "this tunnel script has no '$Kind' list" }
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

if (-not (Test-Path $TunnelScript)) { Stop-WithError "tunnel script not found: $TunnelScript. Set the tunnel up first (references/setup.md)." }
# With "powershell -File" a comma list arrives as one string, so split it here.
$names = @($Domain | Where-Object { $_ } | ForEach-Object { $_ -split ',' } | Where-Object { $_.Trim() } |
  ForEach-Object { ConvertTo-HostName $_ } | Select-Object -Unique)
if ($Action -in 'test', 'add', 'remove', 'verify' -and -not $names) { Stop-WithError "-Domain is required for $Action" }

switch ($Action) {
  'list' { Get-Rules ([IO.File]::ReadAllText($TunnelScript)) }

  'test' {
    foreach ($n in $names) {
      $a = Get-CurlResult $n @('--noproxy', '*')
      $b = Get-CurlResult $n @('-x', "socks5h://127.0.0.1:$SocksPort")
      Write-Host ("{0}: direct exit={1} http={2} | tunnel exit={3} http={4}" -f $n, $a.Exit, $a.Http, $b.Exit, $b.Http)
    }
  }

  'add' {
    $text = [IO.File]::ReadAllText($TunnelScript)
    $sites = @(Get-SiteList $text $Mode); $added = @()
    foreach ($n in $names) {
      # A subdomains rule for x is pointless only when x itself is already fully covered.
      $by = Find-Rule $text $n
      if ($Mode -eq 'subdomains' -and $by -notlike 'all *') { $by = $null }
      if (-not $by -and $sites -contains $n) { $by = "$Mode $n" }
      if ($by) { Write-Host "skip $n (already covered by rule: $by)" } else { $sites += $n; $added += $n }
    }
    if ($added) { Set-SiteList $Mode $sites; Write-Host "added ($Mode): $($added -join ', '). Run reload next." } else { Write-Host 'nothing to add' }
  }

  'remove' {
    $hit = @()
    foreach ($k in $lists.Keys) {
      $sites = @(Get-SiteList ([IO.File]::ReadAllText($TunnelScript)) $k)
      $gone = @($names | Where-Object { $sites -contains $_ })
      if ($gone) {
        Set-SiteList $k @($sites | Where-Object { $gone -notcontains $_ }); $hit += $gone
        Write-Host "removed ($k): $($gone -join ', '). Run reload next."
      }
    }
    $names | Where-Object { $hit -notcontains $_ } | ForEach-Object { Write-Host "skip $_ (not in any list)" }
  }

  'reload' {
    $all = Get-CimInstance Win32_Process
    $leaf = [regex]::Escape((Split-Path $TunnelScript -Leaf))
    $keep = @($all | Where-Object { $_.Name -eq 'cmd.exe' -and $_.CommandLine -match [regex]::Escape($Keepalive) } | ForEach-Object { $_.ProcessId })
    $tun = @($all | Where-Object { $_.Name -eq 'powershell.exe' -and $_.CommandLine -match "-File\s+`"?[^`"]*$leaf" -and $keep -contains $_.ParentProcessId })
    # Several copies can run on different ports: keep the one that serves this PAC file.
    if ($tun.Count -gt 1) {
      $owner = @(Get-NetTCPConnection -State Listen -LocalPort ([Uri]$PacUrl).Port -ErrorAction SilentlyContinue | ForEach-Object { $_.OwningProcess })
      $tun = @($tun | Where-Object { $owner -contains $_.ProcessId })
    }
    # Without the keepalive loop nothing would start the tunnel again after it is stopped.
    if ($tun.Count -ne 1) { Stop-WithError "expected 1 tunnel process under $Keepalive, found $($tun.Count); nothing was stopped" }
    & taskkill.exe /T /F /PID $tun[0].ProcessId | Out-Null
    if ($LASTEXITCODE -ne 0) { Stop-WithError "could not stop process $($tun[0].ProcessId)" }
    $want = @(Get-Rules ([IO.File]::ReadAllText($TunnelScript))) -join ','
    $end = (Get-Date).AddSeconds($WaitSeconds)
    while ((Get-Date) -lt $end) {
      Start-Sleep -Seconds 2
      $pac = Get-LivePac
      if ($pac -and (@(Get-Rules $pac) -join ',') -eq $want -and (Test-Port $SocksPort)) { Write-Host 'reloaded: PAC is current and the tunnel is up'; exit 0 }
    }
    Stop-WithError "tunnel not ready after $WaitSeconds s"
  }

  'verify' {
    $pac = Get-LivePac
    if (-not $pac) { Stop-WithError "PAC server does not answer: $PacUrl" }
    $bad = 0
    foreach ($n in $names) {
      $rule = Find-Rule $pac $n
      $r = Get-CurlResult $n @('-x', "socks5h://127.0.0.1:$SocksPort")
      if (-not $rule -or $r.Exit -ne 0) { $bad++ }
      Write-Host ("{0}: live rule={1} | tunnel exit={2} http={3}" -f $n, $(if ($rule) { $rule } else { 'none' }), $r.Exit, $r.Http)
    }
    if ($bad) { exit 1 }
  }
}
