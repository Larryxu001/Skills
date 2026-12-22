#!/usr/bin/env bash
# Server side (Ubuntu/Debian). Installs tinyproxy, listening on the server's loopback only.
# The browser route needs nothing but sshd; tinyproxy serves tools that cannot use SOCKS.
#   bash setup-server.sh --check          read-only report
#   bash setup-server.sh --print-config   show the tinyproxy config
#   sudo bash setup-server.sh             install
set -euo pipefail

config() { cat <<'C'
User tinyproxy
Group tinyproxy
Port 8888
Listen 127.0.0.1
Timeout 600
LogFile "/var/log/tinyproxy/tinyproxy.log"
LogLevel Warning
MaxClients 100
Allow 127.0.0.1
ConnectPort 443
ConnectPort 80
DisableViaHeader Yes
C
}

check() {
  echo "system: $(. /etc/os-release; echo "$PRETTY_NAME") $(uname -m)"
  echo "tinyproxy: $(systemctl is-active tinyproxy 2>/dev/null || true)"
  local l; l=$(ss -ltnH 'sport = :8888' | awk '{print $4}' | sort -u | tr '\n' ' ')
  echo "port 8888 listens on: ${l:-nothing}"
  case "$l" in *0.0.0.0*|*'*'*|*'[::]'*) echo "DANGER: port 8888 is not limited to loopback"; return 1;; esac
  if curl -s -o /dev/null -m 15 -x http://127.0.0.1:8888 https://github.com/; then echo "proxy test: ok"; else echo "proxy test: failed"; return 1; fi
}

case "${1:-}" in
  --print-config) config; exit ;;
  --check) check; exit ;;
  '') ;;
  *) echo "unknown option: $1" >&2; exit 2 ;;
esac

[ "$(id -u)" = 0 ] || { echo "run with sudo" >&2; exit 1; }
if [ -z "$(command -v tinyproxy)" ] && [ -n "$(ss -ltnH 'sport = :8888')" ]; then
  echo "port 8888 is already used by another program; nothing was changed" >&2; exit 1
fi
apt-get update -q
DEBIAN_FRONTEND=noninteractive apt-get install -y -q tinyproxy curl
f=/etc/tinyproxy/tinyproxy.conf
if ! cmp -s <(config) "$f"; then
  if [ -f "$f" ]; then cp "$f" "$f.bak.$(date +%Y%m%d%H%M%S)"; fi
  config > "$f"
fi
systemctl enable tinyproxy
systemctl restart tinyproxy
sleep 1
check
