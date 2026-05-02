#!/bin/bash
# HTB Agent Setup Script
# Run once before starting a new machine

set -e

echo "=== PHANTOM HTB Agent — Setup ==="

# Check VPN
if ip a show tun0 &>/dev/null; then
    VPN_IP=$(ip a show tun0 | grep 'inet ' | awk '{print $2}' | cut -d/ -f1)
    echo "[✓] HTB VPN connected: tun0 = $VPN_IP"
else
    echo "[✗] tun0 not found. Connect HTB VPN first:"
    echo "    sudo openvpn your_htb_vpn.ovpn"
    exit 1
fi

# Get target IP
if [ -z "$1" ]; then
    read -p "Target IP: " TARGET
else
    TARGET=$1
fi

# Validate IP format
if ! echo "$TARGET" | grep -qE '^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$'; then
    echo "[✗] Invalid IP: $TARGET"
    exit 1
fi

# Ping check
if ping -c 1 -W 2 "$TARGET" &>/dev/null; then
    echo "[✓] Target reachable: $TARGET"
else
    echo "[!] Target not responding to ping (may be filtered — continuing)"
fi

# Get machine name
read -p "Machine name (for wiki): " MACHINE_NAME
MACHINE_NAME=${MACHINE_NAME:-"unknown_$(date +%s)"}

# Generate session ID
SESSION_ID="session_${MACHINE_NAME,,}_$(date +%Y%m%d_%H%M%S)"

# Export environment
export TARGET
export MACHINE_NAME
export SESSION_ID
export ATTACKER_IP=$VPN_IP

echo ""
echo "=== Session Initialized ==="
echo "TARGET=$TARGET"
echo "MACHINE=$MACHINE_NAME"
echo "SESSION=$SESSION_ID"
echo "ATTACKER=$ATTACKER_IP"
echo ""

# Create raw output directory for this session
mkdir -p raw/$SESSION_ID

# Create wiki pages from templates
if [ ! -f "wiki/targets/${MACHINE_NAME}.md" ]; then
    sed "s/MACHINE_NAME/$MACHINE_NAME/g; s/IP_ADDRESS/$TARGET/g; s/SESSION_ID/$SESSION_ID/g" \
        wiki/targets/TEMPLATE.md > wiki/targets/${MACHINE_NAME}.md
    echo "[✓] Created wiki/targets/${MACHINE_NAME}.md"
fi

if [ ! -f "wiki/sessions/${SESSION_ID}.md" ]; then
    sed "s/SESSION_ID/$SESSION_ID/g; s/MACHINE_NAME/$MACHINE_NAME/g" \
        wiki/sessions/TEMPLATE.md > wiki/sessions/${SESSION_ID}.md
    echo "[✓] Created wiki/sessions/${SESSION_ID}.md"
fi

# Update state/session.json
python3 - <<PYEOF
import json, datetime

with open('state/session.json', 'r') as f:
    state = json.load(f)

state['session_id'] = '$SESSION_ID'
state['target']['ip'] = '$TARGET'
state['target']['hostname'] = '$MACHINE_NAME'
state['phase'] = 'RECON'
state['iteration'] = 1

with open('state/session.json', 'w') as f:
    json.dump(state, f, indent=2)

print('[✓] state/session.json updated')
PYEOF

# Append to log
echo "" >> wiki/log.md
echo "## [$(date '+%Y-%m-%d %H:%M')] init | Session started: $MACHINE_NAME ($TARGET)" >> wiki/log.md

echo ""
echo "=== Ready to Hunt ==="
echo "Run in Claude Code: 'Look at CLAUDE.md and start Phase 1 recon on $TARGET'"
echo ""
echo "Quick start commands:"
echo "  nmap -sV -sC -T4 --open $TARGET"
echo "  export TARGET=$TARGET SESSION=$SESSION_ID"
