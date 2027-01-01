#!/bin/bash
# READ-ONLY dry-run of g3_s06_precheck_v13.sh with a sandboxed OUT under /tmp (run inside bench-pilot-disposable).
# NOT S06: no systemd scope, no watchdog/S1/S2, no build, no Docker/proxy/network/budget/keepalive mutation.
# Purpose: catch runtime shell errors (set -u undefined variables, unreachable exits) that static checks cannot.
SRC="/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101/scripts/g3_s06_precheck_v13.sh"
SB="/tmp/v13-precheck-dryrun-$(date +%Y%m%dT%H%M%S)"; mkdir -p "$SB"
python3 - "$SRC" "$SB/pc.sh" "$SB/out" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
old = 'OUT="$EV/03-image/build-v13-precheck"; mkdir -p "$OUT"'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, 'OUT="%s"; mkdir -p "$OUT"' % sys.argv[3])
open(sys.argv[2], "w", encoding="utf-8").write(s)
PY
echo "sandbox=$SB"
echo "-- src sha --"; sha256sum "$SRC"
echo "-- sandbox copy sha (differs only by OUT line) --"; sha256sum "$SB/pc.sh"; diff "$SRC" "$SB/pc.sh"
echo "-- EV 03-image listing before --"; ls "/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101/03-image/"
date -Iseconds
bash "$SB/pc.sh"; echo "PC_RC=$?"
date -Iseconds
echo "=== files ==="; ls -la "$SB/out"
echo "=== precheck-v13.txt ==="; cat "$SB/out/precheck-v13.txt"
echo "=== precheck-v13.json ==="; cat "$SB/out/precheck-v13.json"; echo
echo "=== keepalive-check.txt ==="; cat "$SB/out/keepalive-check.txt"
echo "=== proxy-check.txt ==="; cat "$SB/out/proxy-check.txt"
echo "=== buildx-check.txt (tail 6) ==="; tail -6 "$SB/out/buildx-check.txt"
echo "=== budget-monitor-check.json ==="; cat "$SB/out/budget-monitor-check.json" 2>&1 | head -60
echo "=== daemon-reconcile.json ==="; cat "$SB/out/daemon-reconcile.json" 2>&1 | head -60
echo "-- EV 03-image listing after (must be unchanged) --"; ls "/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101/03-image/"
echo "SANDBOX=$SB"
