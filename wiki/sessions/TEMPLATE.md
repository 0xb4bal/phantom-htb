# Session: SESSION_ID

> Target: [MACHINE_NAME](../targets/MACHINE_NAME.md)
> Date: YYYY-MM-DD
> Duration: HH:MM
> Outcome: IN_PROGRESS

---

## Loop Iterations

### Iteration 1 — Phase: RECON

**Observe:** Fresh target, no prior data.

**Hypotheses:**
1. Web service running → directory bruteforce viable [HIGH]
2. SSH exposed → version-based vuln or weak creds [MED]
3. SMB exposed → anonymous share or EternalBlue [LOW]

**Plan:** Initial nmap scan.

**Command:**
```bash
nmap -sV -sC -T4 --open TARGET
```

**Raw Output:** → `../../raw/SESSION_ID_nmap_01.txt`

**Result:** _Pending_

**Wiki Update:** Will update `targets/MACHINE_NAME.md` with open ports.

---

### Iteration 2 — Phase: ENUM
_Pending next iteration_

---

## Key Findings

- _None yet_

## Blockers / Dead Ends

- _None yet_
