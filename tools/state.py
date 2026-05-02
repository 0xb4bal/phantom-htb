#!/usr/bin/env python3
"""
HTB Agent State Manager
Reads/writes state/session.json
Used by the agent to track progress between iterations
"""

import json
import sys
import datetime
from pathlib import Path

STATE_FILE = Path(__file__).parent.parent / "state" / "session.json"
LOG_FILE = Path(__file__).parent.parent / "wiki" / "log.md"

def load():
    with open(STATE_FILE) as f:
        return json.load(f)

def save(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def log(message):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    phase = load().get("phase", "UNKNOWN")
    with open(LOG_FILE, "a") as f:
        f.write(f"\n## [{ts}] {phase.lower()} | {message}\n")

def add_port(port, protocol, service, version="unknown"):
    s = load()
    entry = {"port": port, "protocol": protocol, "service": service, "version": version}
    if entry not in s["findings"]["open_ports"]:
        s["findings"]["open_ports"].append(entry)
        save(s)
        log(f"port found: {port}/{protocol} {service} {version}")
        print(f"[+] Port added: {port}/{protocol} {service}")

def add_cred(service, username, password, source="unknown"):
    s = load()
    cred = {"service": service, "username": username, "password": password, "source": source}
    s["findings"]["credentials"].append(cred)
    save(s)
    log(f"credential found: {service} {username}:{password} via {source}")
    print(f"[+] Credential added: {username}:{password} @ {service}")

def set_phase(phase):
    valid = ["IDLE", "RECON", "ENUM", "EXPLOIT", "POST_EXPLOIT", "PRIVESC", "COMPLETE"]
    if phase not in valid:
        print(f"[!] Invalid phase: {phase}. Valid: {valid}")
        sys.exit(1)
    s = load()
    old = s["phase"]
    s["phase"] = phase
    s["phases_completed"].append({"phase": old, "completed": datetime.datetime.now().isoformat()})
    save(s)
    log(f"phase transition: {old} → {phase}")
    print(f"[*] Phase: {old} → {phase}")

def set_flag(flag_type, value):
    s = load()
    s["flags"][flag_type] = value
    save(s)
    log(f"FLAG CAPTURED [{flag_type.upper()}]: {value}")
    print(f"[!] FLAG [{flag_type.upper()}]: {value}")

def add_vuln(name, service, severity, notes=""):
    s = load()
    vuln = {"name": name, "service": service, "severity": severity, "notes": notes}
    s["findings"]["vulnerabilities"].append(vuln)
    save(s)
    log(f"vulnerability: {name} on {service} [{severity}]")
    print(f"[+] Vuln added: {name} [{severity}]")

def increment():
    s = load()
    s["iteration"] += 1
    save(s)
    return s["iteration"]

def status():
    s = load()
    print(f"=== PHANTOM State ===")
    print(f"Target:  {s['target']['ip']} ({s['target']['hostname']})")
    print(f"Phase:   {s['phase']}")
    print(f"Iteration: {s['iteration']}")
    print(f"Ports:   {len(s['findings']['open_ports'])}")
    print(f"Creds:   {len(s['findings']['credentials'])}")
    print(f"Vulns:   {len(s['findings']['vulnerabilities'])}")
    print(f"User:    {s['flags']['user'] or 'NOT CAPTURED'}")
    print(f"Root:    {s['flags']['root'] or 'NOT CAPTURED'}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        status()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "status":
        status()
    elif cmd == "phase":
        set_phase(sys.argv[2])
    elif cmd == "flag":
        set_flag(sys.argv[2], sys.argv[3])
    elif cmd == "port":
        add_port(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else "unknown")
    elif cmd == "cred":
        add_cred(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else "unknown")
    elif cmd == "vuln":
        add_vuln(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "log":
        log(" ".join(sys.argv[2:]))
    elif cmd == "iter":
        n = increment()
        print(f"[*] Iteration: {n}")
    else:
        print(f"Unknown command: {cmd}")
        print("Commands: status, phase, flag, port, cred, vuln, log, iter")
