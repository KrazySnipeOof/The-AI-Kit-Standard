# Inventory of one Windows machine for app-network-map.
# Prints TSV lines: <key> TAB <detail>. Every key must end up covered by a box
# in the spec or listed under left_out, or check.py fails.
#   powershell -NoProfile -File inventory_windows.ps1 > pc.tsv
# Reads only. Prints no secret values.
$ErrorActionPreference = 'SilentlyContinue'
function T($k, $d) { "{0}`t{1}" -f $k, (("$d" -replace '\s+', ' ').Trim() | ForEach-Object { if ($_.Length -gt 200) { $_.Substring(0, 200) } else { $_ } }) }

# scheduled tasks you made (root folder, enabled), with what they run
Get-ScheduledTask | Where-Object { $_.TaskPath -eq '\' -and $_.State -ne 'Disabled' -and $_.TaskName -notmatch '^(OneDrive|MicrosoftEdge|GoogleUpdate|NvTm|Adobe)' } | ForEach-Object {
  $a = $_.Actions | Select-Object -First 1
  T "task:$($_.TaskName)" "$($_.State) | $($a.Execute) $($a.Arguments)"
}
# auto-start services that are not Windows' own
Get-CimInstance Win32_Service | Where-Object { $_.State -eq 'Running' -and $_.PathName -and $_.PathName -notmatch '\\Windows\\|svchost' } | ForEach-Object {
  T "service:$($_.Name)" "$($_.DisplayName) | $($_.PathName)"
}
# startup folder and Run keys
Get-CimInstance Win32_StartupCommand | ForEach-Object { T "startup:$($_.Name)" $_.Command }

# listening ports, with the process
$skip = 'svchost|System|lsass|wininit|services|spoolsv|LMS|Idle'
Get-NetTCPConnection -State Listen | ForEach-Object {
  $p = (Get-Process -Id $_.OwningProcess).Name
  if ($p -match "^($skip)$") { return }
  $a = $_.LocalAddress
  $scope = if ($a -match '^(127\.|::1)') { 'loopback' } elseif ($a -in '0.0.0.0', '::') { 'all' } elseif ($a -match '^100\.|^fd7a:') { 'tailnet' } else { $a }
  T "port:tcp:$($_.LocalPort):$scope" "$p on $a"
} | Sort-Object -Unique

# firewall: inbound allow rules for programs you installed
Get-NetFirewallRule -Direction Inbound -Action Allow -Enabled True | Where-Object { $_.DisplayGroup -eq $null -or $_.DisplayGroup -eq '' } | ForEach-Object {
  $pf = ($_ | Get-NetFirewallPortFilter); $af = ($_ | Get-NetFirewallApplicationFilter)
  T "firewall-rule:$($_.DisplayName)" "$($pf.Protocol) $($pf.LocalPort) $($af.Program) profile=$($_.Profile)"
}
T "firewall:profiles" ((Get-NetFirewallProfile | ForEach-Object { "$($_.Name)=$($_.Enabled)" }) -join ' ')
$rdp = (Get-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server').fDenyTSConnections
T "remote:rdp" $(if ($rdp -eq 0) { 'enabled' } else { 'disabled' })
if (Get-Service sshd) { T "remote:sshd" (Get-Service sshd).Status }

# network: cards, addresses, gateway, DNS, VPN
Get-NetAdapter | Where-Object Status -eq 'Up' | ForEach-Object { T "nic:$($_.Name)" "$($_.InterfaceDescription) $($_.LinkSpeed)" }
Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254)' } | ForEach-Object { T "addr:$($_.InterfaceAlias)" "$($_.IPAddress)/$($_.PrefixLength)" }
$r = Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Sort-Object RouteMetric | Select-Object -First 1
T "route:default" "$($r.NextHop) via $($r.InterfaceAlias)"
T "dns:resolver" ((Get-DnsClientServerAddress -AddressFamily IPv4 | Where-Object { $_.ServerAddresses } | Select-Object -First 1).ServerAddresses -join ',')
$ts = "$env:ProgramFiles\Tailscale\tailscale.exe"
if (Test-Path $ts) { T "vpn:tailscale" "$(& $ts ip -4 | Select-Object -First 1)" }
if (Get-Command wsl.exe) { $d = (wsl.exe -l -q) -replace "`0", '' | Where-Object { $_ }; if ($d) { T "wsl:distros" ($d -join ',') } }
if (Get-Command docker) { docker ps --format '{{.Names}}' | ForEach-Object { T "container:$_" 'running' } }

# who it talks to: remote peers by process (skip browsers and Windows)
$skipOut = 'chrome|msedge|firefox|svchost|System|OneDrive|Teams|Discord|Spotify|SearchHost|explorer'
Get-NetTCPConnection -State Established | Where-Object { $_.RemoteAddress -notmatch '^(127\.|::1|0\.0\.0\.0)' } | ForEach-Object {
  [pscustomobject]@{ p = (Get-Process -Id $_.OwningProcess).Name; port = $_.RemotePort; ip = $_.RemoteAddress }
} | Where-Object { $_.p -notmatch "^($skipOut)$" } | Group-Object p, port | ForEach-Object {
  $g = $_.Group; T "conn:$($g[0].p):$($g[0].port)" "$($g.Count) to $((($g.ip | Sort-Object -Unique) | Select-Object -First 6) -join ', ')"
}
