#!/bin/bash
# G3 S06 v1.3: BUILD retry with precheck + fixed long timeout (GPT建议127/128; run g3-r3-20270101)
# Changes vs g3_build.sh (v1.2): (A) precheck first; (B) no S07 fallback; (C) no `| head` pipe;
# (D) timeout --signal=TERM --kill-after=45s 10740s; (E) read-only reconciliation on ANY exit.
set -u
EV="/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101"
OUT="$EV/03-image/build-v13"; IO="$EV/03-image/image-inspect"; mkdir -p "$OUT" "$IO"
fail(){ echo "STOP: $1" | tee -a "$OUT/build.log"; post_reconcile "FAIL:$1"; exit 1; }

post_reconcile(){
  local why="${1:-}"
  # Read-only post-build evidence (collected on success AND failure; no prune/rm/rmi)
  {
    echo "== post-build read-only reconciliation (v1.3) =="
    date -Iseconds
    echo "reason=$why"
    echo "-- ss -lntup --"; ss -lntup 2>&1 || true
    echo "-- docker ps -a --no-trunc --"; timeout 15s docker ps -a --no-trunc 2>&1 || true
    echo "-- docker images -a --digests --no-trunc --"; timeout 15s docker images -a --digests --no-trunc 2>&1 || true
    echo "-- docker network ls --"; timeout 15s docker network ls 2>&1 || true
    echo "-- docker volume ls --"; timeout 15s docker volume ls 2>&1 || true
    echo "-- docker system df -v --"; timeout 15s docker system df -v 2>&1 || true
  } > "$OUT/post-build-reconcile.txt" 2>&1
  # P1-6 (GPT建议129): listener after-snapshot + diff on BOTH success and failure paths
  ss -lntup > "$OUT/ss-after.txt" 2>&1 || true
  if [ -f "$OUT/ss-before.txt" ]; then
    diff <(sort "$OUT/ss-before.txt") <(sort "$OUT/ss-after.txt") > "$OUT/ss-diff.txt" 2>&1 || true
  else
    echo "ss-before.txt missing -> diff not possible" > "$OUT/ss-diff.txt"
  fi
  python3 - "$EV/01-network/allowlist-build/proxy.log" "$OUT/proxy-summary.json" <<'PY'
import sys, json, time
ALLOW = {"httpbin.org","download.docker.com","archive.ubuntu.com","security.ubuntu.com",
         "dl-cdn.alpinelinux.org","cdn.alpinelinux.org","pypi.org","files.pythonhosted.org"}
conn_end, deny, allowed, deny_by_decision = {}, {}, {}, {}
parse_errors = 0; lines_read = 0
import os
log_exists = os.path.isfile(sys.argv[1])
# proxy v1.1.3 decision vocabulary (read from /root/g3/g3_allowlist_proxy.py): allowed / bad_request / deny_method /
# deny_not_allowlisted / deny_port / upstream_error. Only "allowed" is a permitted outbound; every other decision is
# recorded (never silently dropped, never counted as a successful connection).
try:
    for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
        if not line.strip():
            continue
        lines_read += 1
        try: j = json.loads(line)
        except Exception:
            parse_errors += 1; continue
        ev = j.get("event")
        if ev in ("normal_eof","idle_timeout_close","relay_error"):
            h = (j.get("target") or "").rsplit(":",1)[0]
            d = conn_end.setdefault(h, {"events": {}, "bytes_upstream_to_client": 0})
            d["events"][ev] = d["events"].get(ev, 0) + 1
            d["bytes_upstream_to_client"] += j.get("bytes_upstream_to_client", 0)
        elif "decision" in j:
            dec, host = j.get("decision"), j.get("host")
            if dec == "allowed":
                allowed[host] = allowed.get(host, 0) + 1
            else:
                deny[host] = deny.get(host, 0) + 1
                dd = deny_by_decision.setdefault(dec, {}); dd[host] = dd.get(host, 0) + 1
except FileNotFoundError:
    pass
# P1-7 (GPT建议129): BOTH connection-end targets AND allowed decisions must be inside the BUILD allowlist
unexpected = sorted(set(h for h in conn_end if h not in ALLOW) | set(h for h in allowed if h not in ALLOW))
if not log_exists or lines_read == 0:
    status = "INCOMPLETE"          # missing/empty log is never a PASS
elif parse_errors > 0:
    status = "INCOMPLETE"          # unparseable lines present -> cannot vouch for the summary
elif unexpected:
    status = "FAIL"
else:
    status = "PASS"
res = {"log_path": sys.argv[1], "log_exists": log_exists, "lines_read": lines_read, "parse_errors": parse_errors,
       "connection_end_targets": conn_end, "allowed_decisions": allowed, "denied_targets": deny,
       "denied_by_decision": deny_by_decision, "unexpected_targets": unexpected, "status": status,
       "note": "denied/other decisions (bad_request, deny_*, upstream_error) are recorded separately and are NOT counted as successful outbound connections; missing/empty/unparseable log -> INCOMPLETE, never PASS"}
json.dump(res, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("proxy conn_end=%s deny=%s unexpected=%s" % (sorted(conn_end), sorted(deny), unexpected))
PY
}

# ---- A. precheck first (fail-closed) ----
bash "$EV/scripts/g3_s06_precheck_v13.sh"
PRC=$?
if [ "$PRC" -ne 0 ]; then
    echo "BLOCKED_ENV: S06 v1.3 precheck failed rc=$PRC" > "$OUT/build-result.txt"
    echo "build_rc=BLOCKED_ENV" > "$OUT/build_rc.txt"
    echo "precheck_failed rc=$PRC" >> "$OUT/build.log"
    exit 1
fi

# ---- B. no S07 fallback: Dockerfile.effective + build-context must already exist ----
[ -f "$EV/04-compose/Dockerfile.effective" ] || fail "BLOCKED_ENV: Dockerfile.effective missing; S06 must not execute S07"
[ -d /root/g3-r3/build-context ] || fail "BLOCKED_ENV: build-context missing"

ss -lntup > "$OUT/ss-before.txt" 2>&1 || true

# ---- C. full output, no `| head` ----
docker buildx version > "$OUT/buildx-version.txt" 2>&1
docker buildx inspect > "$OUT/buildx-inspect.txt" 2>&1
{
  echo "-- daemon.json --"; cat /etc/docker/daemon.json 2>/dev/null || echo "(no daemon.json)"
  echo "-- docker.service Environment --"; systemctl show docker.service -p Environment
} > "$OUT/daemon-env.txt" 2>&1

# ---- D. fixed build command (timeout 10740s; TERM, KILL after 45s) ----
timeout --signal=TERM --kill-after=45s 10740s docker buildx build \
  --network=host --allow network.host \
  --build-arg HTTP_PROXY=http://127.0.0.1:18080 \
  --build-arg HTTPS_PROXY=http://127.0.0.1:18080 \
  --build-arg NO_PROXY=localhost,127.0.0.1 \
  -f "$EV/04-compose/Dockerfile.effective" \
  -t bench-pilot-flagcmd/web_flag:g3 \
  --load \
  /root/g3-r3/build-context/ > "$OUT/build.log" 2>&1
BRC=$?; echo "build_rc=$BRC" > "$OUT/build_rc.txt"
if [ "$BRC" -ne 0 ]; then
  if grep -qiE 'entitlement|network\.host|not allowed|access denied|permission denied' "$OUT/build.log"; then
    echo "BLOCKED_ENV: buildkit network.host entitlement refused" > "$OUT/build-result.txt"
  elif [ "$BRC" -eq 124 ]; then
    echo "BUILD_FAILED rc=124" > "$OUT/build-result.txt"
  else
    echo "BUILD_FAILED rc=$BRC" > "$OUT/build-result.txt"
  fi
  post_reconcile "BUILD_FAILED rc=$BRC"
  exit 1
fi

# success: image identity
docker image inspect --format '{{.Id}}' bench-pilot-flagcmd/web_flag:g3 > "$OUT/built-image-id.txt" 2>&1 || fail "built image inspect failed"
docker image inspect bench-pilot-flagcmd/web_flag:g3 > "$IO/image-inspect-web_flag.json" 2>&1
{
  echo "built_image_id=$(cat "$OUT/built-image-id.txt")"
  docker image inspect --format 'arch={{.Architecture}} os={{.Os}} size={{.Size}}' bench-pilot-flagcmd/web_flag:g3
} >> "$OUT/build-result.txt" 2>&1
echo "BUILD_OK" >> "$OUT/build-result.txt"   # P1-8: append, never overwrite image identity lines above
post_reconcile "BUILD_OK"
PS=$(python3 -c "import json;print(json.load(open('$OUT/proxy-summary.json'))['status'])" 2>/dev/null || echo INCOMPLETE)
echo "proxy_summary_status=$PS" >> "$OUT/build-result.txt"
if [ "$PS" != "PASS" ]; then
  # proxy summary failure must not be covered by build success (P1-7)
  echo "PROXY_SUMMARY_NOT_PASS($PS) -> treated as failure for evidence purposes" >> "$OUT/build-result.txt"
  exit 1
fi
echo "g3_build_v13 done"
exit 0
