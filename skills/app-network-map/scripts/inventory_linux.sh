#!/usr/bin/env bash
# Inventory of one Linux machine for app-network-map.
# Prints TSV lines: <key> TAB <detail>. Every key must end up covered by a box
# in the spec or listed under left_out, or check.py fails.
# Run as root so ports show their processes:  bash inventory_linux.sh > host.tsv
# Reads only. Prints no secret values (sshd settings and ufw rules are not secrets).
set -u
t(){ printf '%s\t%s\n' "$1" "$2"; }

# services that are running, minus the stock OS ones
STOCK='^(cloud-init|cron|dbus|fwupd|getty@|serial-getty@|ModemManager|multipathd|polkit|rsyslog|ssh|sshd|systemd-|udisks2|unattended-upgrades|upower|user@|snapd|networkd-dispatcher|irqbalance|packagekit|accounts-daemon|qemu-guest-agent|chrony|atd|thermald|wpa_supplicant|NetworkManager|avahi-daemon|containerd)'
systemctl list-units --type=service --state=running --no-legend --plain 2>/dev/null | awk '{print $1}' | while read -r u; do
  [[ "$u" =~ $STOCK ]] && continue
  t "service:$u" "$(systemctl show -p ExecStart --value "$u" 2>/dev/null | sed -E 's/.*argv\[\]=([^;]*);.*/\1/' | cut -c1-160)"
done
# enabled but not running (crashed or stopped) units from the same set
systemctl list-units --type=service --state=failed --no-legend --plain 2>/dev/null | awk '{print $1}' | while read -r u; do t "service-failed:$u" "failed"; done
systemctl list-timers --all --no-legend --plain 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i ~ /\.timer$/) print $i}' | while read -r u; do
  [[ "$u" =~ ^(apt-|dpkg-|e2scrub|fstrim|fwupd|logrotate|man-db|motd-news|sysstat|systemd-|update-notifier|xfs_scrub|snapd) ]] && continue
  t "timer:$u" "$(systemctl show -p Unit --value "$u")"
done
for f in /etc/crontab /etc/cron.d/* /var/spool/cron/crontabs/*; do
  [ -f "$f" ] || continue
  grep -Ev '^\s*(#|$|[A-Z_]+=)' "$f" 2>/dev/null | grep -v 'run-parts' | while read -r l; do t "cron:$(basename "$f"):$(echo "$l" | md5sum | cut -c1-8)" "$l"; done
done
command -v docker >/dev/null && docker ps --format '{{.Names}}\t{{.Image}} {{.Ports}}' 2>/dev/null | while IFS=$'\t' read -r n d; do t "container:$n" "$d"; done

# listening ports with the process
ss -ltnupH 2>/dev/null | awk '{print $1, $5, $7}' | while read -r proto addr proc; do
  port="${addr##*:}"; host="${addr%:*}"; p=$(echo "$proc" | sed -E 's/.*\(\("([^"]+)".*/\1/')
  case "$host" in 127.*|\[::1\]|::1) scope=loopback;; 0.0.0.0|\*|\[::\]) scope=all;; 100.*|*tailscale*|\[fd7a:*) scope=tailnet;; *) scope="$host";; esac
  t "port:$proto:$port:$scope" "$p on $addr"
done | sort -u

# firewall and remote access
if command -v ufw >/dev/null; then
  ufw status 2>/dev/null | head -1 | sed 's/^/ufw /' | while read -r l; do t "firewall:ufw" "$l"; done
  ufw status 2>/dev/null | awk 'NR>4 && NF' | while read -r l; do t "firewall-rule:$(echo "$l" | awk '{print $1}')" "$l"; done
fi
sshd -T 2>/dev/null | grep -Ei '^(port|permitrootlogin|passwordauthentication|pubkeyauthentication) ' | while read -r k v; do t "sshd:$k" "$v"; done
fails=$(journalctl -u ssh -u sshd --since '24 hours ago' --no-pager 2>/dev/null | grep -Ec 'Invalid user|Failed password')
t "sshd:failed-logins-24h" "${fails:-0}"

# network: cards, addresses, route, DNS, VPN
ip -br link 2>/dev/null | awk '$1!="lo"{print $1, $2}' | while read -r n s; do t "nic:$n" "$s $(ethtool -i "$n" 2>/dev/null | awk '/^driver/{print $2}')"; done
ip -br -4 addr 2>/dev/null | awk '$1!="lo"{print $1, $3}' | while read -r n a; do t "addr:$n" "$a"; done
t "route:default" "$(ip route show default 2>/dev/null | head -1)"
t "dns:resolver" "$(resolvectl dns 2>/dev/null | awk -F: 'NF>1 && $2!~/^ *$/{print $2}' | head -1 | xargs)"
command -v tailscale >/dev/null && t "vpn:tailscale" "$(tailscale ip -4 2>/dev/null | head -1) serve: $(tailscale serve status 2>/dev/null | grep -E 'https?://|proxy' | tr -s ' ' | tr '\n' ';' | cut -c1-200)"

# who it talks to: remote peers of established connections, by process
MINE=" $(hostname -I 2>/dev/null) "
ss -tnpH state established 2>/dev/null | awk '{print $4, $5}' | while read -r peer proc; do
  ip0="${peer%:*}"; ip0="${ip0#[}"; ip0="${ip0%]}"; ip0="${ip0%%%*}"
  [[ "$MINE" == *" $ip0 "* ]] && continue   # the other end is this machine (local clients of its own servers)
  [ "${peer##*:}" -ge 32768 ] 2>/dev/null && continue   # we are the server; the port is the client's
  p=$(echo "$proc" | sed -E 's/.*\(\("([^"]+)".*/\1/'); echo "$p ${peer%:*} ${peer##*:}"
done | sort | uniq -c | while read -r n p ip port; do
  case "$ip" in 127.*|\[::1\]) continue;; esac
  t "conn:$p:$port" "$n to $ip"
done | awk -F'\t' '{a[$1]=a[$1]?a[$1]", "$2:$2} END{for(k in a) printf "%s\t%s\n", k, substr(a[k],1,200)}'
