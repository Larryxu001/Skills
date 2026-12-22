# Route selected sites through your own server over SSH. Made by setup-client.ps1.
#  - SOCKS5 proxy on 127.0.0.1:@@SOCKS@@, HTTP proxy on 127.0.0.1:@@HTTP@@ (tinyproxy on the server)
#  - PAC file on http://localhost:@@PAC@@/proxy.pac, which tells the browser what goes through the server
$ErrorActionPreference = 'Continue'
$env:HOME = $env:USERPROFILE
# cloudflared would try to reach Cloudflare through these.
$env:HTTPS_PROXY = $null; $env:HTTP_PROXY = $null; $env:ALL_PROXY = $null

$pac = @'
function FindProxyForURL(url, host) {
  host = host.toLowerCase();
  if (isPlainHostName(host) || host === "127.0.0.1" || dnsDomainIs(host, ".local")) return "DIRECT";
  var tunnel = "SOCKS5 127.0.0.1:@@SOCKS@@; SOCKS 127.0.0.1:@@SOCKS@@";
  // The domain and every subdomain.
  var viaOracle = [];
  for (var i = 0; i < viaOracle.length; i++) {
    if (host === viaOracle[i] || dnsDomainIs(host, "." + viaOracle[i])) return tunnel;
  }
  // Every subdomain, but not the bare domain or www.
  var subdomainsOnly = [];
  for (var j = 0; j < subdomainsOnly.length; j++) {
    var d = subdomainsOnly[j];
    if (host !== "www." + d && dnsDomainIs(host, "." + d)) return tunnel;
  }
  // Only these exact hosts.
  var exactHosts = [];
  for (var k = 0; k < exactHosts.length; k++) {
    if (host === exactHosts[k]) return tunnel;
  }
  return "@@DEFAULT@@";
}
'@

# ssh loop in the background: reconnect 5 s after any drop.
# Its last error message is kept in oracle-tunnel.log.
Start-Job -ArgumentList "$PSScriptRoot\oracle-tunnel.log" -ScriptBlock {
  param($log)
  # Git's ssh needs its own folder on PATH for helpers such as sh and env.
  $env:PATH = (Split-Path '@@SSH@@') + ";$env:PATH"
  while ($true) {
    & '@@SSH@@' -N -D 127.0.0.1:@@SOCKS@@ -L 127.0.0.1:@@HTTP@@:127.0.0.1:8888 -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 '@@ALIAS@@' 2>$log
    Start-Sleep -Seconds 5
  }
} | Out-Null

# PAC server. A raw TCP listener on loopback needs no admin rights (HttpListener does).
$body = [Text.Encoding]::UTF8.GetBytes($pac)
$head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: application/x-ns-proxy-autoconfig`r`nContent-Length: $($body.Length)`r`nConnection: close`r`n`r`n")
$ls = @()
foreach ($ip in [Net.IPAddress]::Loopback, [Net.IPAddress]::IPv6Loopback) {
  try { $x = New-Object Net.Sockets.TcpListener($ip, @@PAC@@); $x.Start(); $ls += $x } catch {}
}
if (-not $ls) { exit 1 }
while ($true) {
  $l = $ls | Where-Object { $_.Pending() } | Select-Object -First 1
  if (-not $l) { Start-Sleep -Milliseconds 100; continue }
  try {
    $c = $l.AcceptTcpClient(); $c.ReceiveTimeout = 2000; $s = $c.GetStream()
    $buf = New-Object byte[] 4096
    try { [void]$s.Read($buf, 0, $buf.Length) } catch {}
    $s.Write($head, 0, $head.Length); $s.Write($body, 0, $body.Length); $s.Flush(); $c.Close()
  } catch { Start-Sleep -Milliseconds 200 }
}
