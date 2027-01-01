#!/bin/bash
# G3 S06 v1.3 precheck (GPT建议128 §2.3 + GPT建议129 P0/P1 fixes): READ-ONLY, fail-closed.
# Never starts/stops/restarts/modifies Docker, proxy, network rules, budget monitor, watchdog, S1 or S2.
# Any unverifiable / mismatched item -> non-zero exit; the ONLY PASS exit is the final line.
set -u
EV="/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101"
OUT="$EV/03-image/build-v13-precheck"; mkdir -p "$OUT"
FAILS=()
PASS_N=0
LOG="$OUT/precheck-v13.txt"
ok(){ PASS_N=$((PASS_N+1)); echo "PASS  $1" | tee -a "$LOG"; }
bad(){ FAILS+=("$1"); echo "FAIL  $1" | tee -a "$LOG"; }
echo "== G3 S06 v1.3 precheck (read-only; v1.3 rev2 per GPT建议129) ==" > "$LOG"
date -Iseconds >> "$LOG"

# ---------- 核验 0: script version + SHA binding ----------
{
  echo "== 核验0 script SHA binding =="; date -Iseconds
  if [ -f "$EV/00-precheck/v13-script-sha256.txt" ]; then
    echo "-- bound manifest --"; cat "$EV/00-precheck/v13-script-sha256.txt"
    echo "-- sha256sum -c (from \$EV) --"
    (cd "$EV" && sha256sum -c 00-precheck/v13-script-sha256.txt) 2>&1; echo "sha_c_rc=$?"
  else
    echo "BOUND_MANIFEST_MISSING"
  fi
  echo "-- actual new --"; sha256sum "$EV/scripts/g3_driver_v13.py" "$EV/scripts/g3_build_v13.sh" "$EV/scripts/g3_s06_precheck_v13.sh" 2>&1
  echo "-- original (must be unchanged) --"; sha256sum "$EV/scripts/g3_driver.py" "$EV/scripts/g3_build.sh" 2>&1
} > "$OUT/script-sha256-check.txt" 2>&1
SHA_C_RC=$(sed -n 's/^sha_c_rc=//p' "$OUT/script-sha256-check.txt" | tail -1)
ORIG_DRIVER=$(sha256sum "$EV/scripts/g3_driver.py" | awk '{print $1}')
ORIG_BUILD=$(sha256sum "$EV/scripts/g3_build.sh" | awk '{print $1}')
if [ -f "$EV/00-precheck/v13-script-sha256.txt" ] && [ "${SHA_C_RC:-1}" = "0" ]; then ok "核验0 新脚本 SHA 与 v13-script-sha256.txt 一致"; else bad "核验0 v13-script-sha256.txt 缺失或 sha256sum -c 失败"; fi
if [ "$ORIG_DRIVER" = "6fb08a1d7314df203ccfa569faa710b83a569b77f8073291ad7214c72ff0e2c2" ] && [ "$ORIG_BUILD" = "d8307cd9331ecdee646d1f4b9ff7547c57480ea6e068613f7059bd6575fa3719" ]; then ok "核验0 原脚本 SHA 不变（driver 6fb08a1d… / build d8307cd9…）"; else bad "核验0 原脚本 SHA 已变化"; fi

# ---------- 核验 1: Windows budget monitor (state fields + Windows identity file schema) ----------
BSTATE="$EV/08-budget/budget_state.json"
WINID="$EV/08-budget/budget-monitor-process-check.json"
python3 - "$BSTATE" "$WINID" "$OUT/budget-monitor-check.json" <<'PY'
import json, sys, time, os, datetime
p, winp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
EXP_PID, EXP_FT = 23164, 134432544319860552
EXP_EXE = r"D:\python\python3.12.10\python.exe"
EXP_NAME = "python.exe"
EXP_LOG = r"ic27-tmp\g3-r3-20270101\08-budget\budget_samples.jsonl"
EXP_STATE = r"ic27-tmp\g3-r3-20270101\08-budget\budget_state.json"
c = {}; res = {"checks": c}
try:
    st = json.load(open(p, encoding="utf-8"))
    ts = datetime.datetime.fromisoformat(st["ts"])
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
    age = (now - ts).total_seconds()
    mt = time.time() - os.path.getmtime(p)
    res["state"] = st; res["state_age_s"] = round(age, 3); res["state_mtime_age_s"] = round(mt, 3)
    c["state_pid_is_23164"] = st.get("pid") == EXP_PID
    c["state_filetime"] = st.get("proc_start_utc_filetime") == EXP_FT
    c["state_status_ok"] = st.get("status") == "OK"
    c["state_ts_fresh_0_to_10"] = (0.0 <= age <= 10.0) and ts.tzinfo is not None
    c["state_mtime_fresh_0_to_10"] = (0.0 <= mt <= 10.0)
    # Windows identity file: full schema + content check (P1-1)
    if os.path.exists(winp):
        mt_w = time.time() - os.path.getmtime(winp)
        res["windows_identity_file_mtime_age_s"] = round(mt_w, 3)
        c["windows_identity_file_fresh_le_300s"] = (0.0 <= mt_w <= 300.0)
        try:
            w = json.load(open(winp, encoding="utf-8"))
            res["windows_identity"] = w
            pr = w.get("process", {})
            cmd = pr.get("CommandLine") or ""
            c["win_pid_23164"] = pr.get("PID") == EXP_PID
            c["win_filetime"] = pr.get("proc_start_utc_filetime") == EXP_FT
            c["win_executable_path"] = (pr.get("ExecutablePath") or "").lower() == EXP_EXE.lower()
            c["win_name"] = (pr.get("Name") or pr.get("ProcessName")) == EXP_NAME
            c["win_cmdline_has_log"] = EXP_LOG in cmd
            c["win_cmdline_has_state"] = EXP_STATE in cmd
            c["win_cmdline_has_monitor_script"] = "g1e_budget_monitor.py" in cmd
            c["win_ok_true"] = w.get("ok") is True
            c["win_matches_gate0_record"] = w.get("matches_gate0_record") is True
        except Exception as e:
            res["windows_identity_error"] = repr(e); c["win_ok_true"] = False; c["win_matches_gate0_record"] = False
    else:
        c["windows_identity_file_fresh_le_300s"] = False; c["win_ok_true"] = False; c["win_matches_gate0_record"] = False
    res["ok"] = all(c.values())
except Exception as e:
    res["error"] = repr(e); res["ok"] = False
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"ok": res["ok"], "checks": c, "age": res.get("state_age_s")}, ensure_ascii=False))
PY
BM=$(python3 -c "import json;print(json.load(open('$OUT/budget-monitor-check.json'))['ok'])")
if [ "$BM" = "True" ]; then ok "核验1 预算监控 state（pid/FILETIME/status/0≤age≤10/0≤mtime≤10）+ Windows 身份文件 schema 与 Gate 0 记录一致"; else bad "核验1 预算监控身份或新鲜度无法确认（见 budget-monitor-check.json）"; fi

# ---------- 核验 2: Docker Engine ----------
{
  echo "== 核验2 Docker Engine =="; date -Iseconds
  echo "-- is-active x3 --"; systemctl is-active docker.service docker.socket containerd.service
  echo "-- docker version --"; docker version 2>&1
  echo "-- docker info (summary) --"; docker info --format 'ServerVersion={{.ServerVersion}} Arch={{.Architecture}} Cgroup={{.CgroupVersion}} Driver={{.Driver}}' 2>&1
  echo "-- docker socket --"; ls -la /var/run/docker.sock 2>&1
  echo "-- tcp 2375/2376 --"; ss -lntp 2>/dev/null | grep -E ':2375|:2376' || echo none
  echo "-- npipe --"; echo "npipe_not_applicable_on_linux=recorded"
} > "$OUT/engine-check.txt" 2>&1
ACT3=$(grep -c '^active$' "$OUT/engine-check.txt")
SV=$(grep -o 'ServerVersion=[0-9.]*' "$OUT/engine-check.txt" | head -1)
if [ "$ACT3" = "3" ] && [ "$SV" = "ServerVersion=29.10.2" ] && ! grep -q ':2375\|:2376' "$OUT/engine-check.txt"; then ok "核验2 Docker Engine active×3 / ServerVersion 29.10.2 / 无 TCP"; else bad "核验2 Docker Engine 状态/版本/边界异常 (active=$ACT3 $SV)"; fi

# ---------- 核验 3: BUILD proxy identity + EXACT 127.0.0.1:18080 listen (P0-3) ----------
PROXY_PID=1442; PROXY_ST=24127
{
  echo "== 核验3 BUILD proxy =="; date -Iseconds
  echo "-- expected --"; echo "pid=$PROXY_PID starttime=$PROXY_ST bind=127.0.0.1 port=18080"
  echo "-- /proc stat starttime --"; awk '{print "starttime="$22}' "/proc/$PROXY_PID/stat" 2>&1
  echo "-- cmdline --"; tr '\0' ' ' < "/proc/$PROXY_PID/cmdline" 2>&1; echo
  echo "-- ss -lntp 18080 (raw) --"; ss -lntp 2>/dev/null | grep 18080 || echo NO_LISTEN
  echo "-- proxy.log proxy_start --"; head -1 "$EV/01-network/allowlist-build/proxy.log" 2>&1
} > "$OUT/proxy-check.txt" 2>&1
PST=$(awk '{print $22}' "/proc/$PROXY_PID/stat" 2>/dev/null)
PCMD=$(tr '\0' ' ' < "/proc/$PROXY_PID/cmdline" 2>/dev/null)
# exact bind assertion: local address column must be exactly 127.0.0.1:18080 and the owning pid must be PROXY_PID
PLISTEN=$(ss -lntp 2>/dev/null | awk -v pid="$PROXY_PID" 'NR>1 && $4=="127.0.0.1:18080" && index($0, "pid=" pid ",") {n++} END{print n+0}')
# POTHER: ANY listener on :18080 that is not exactly (127.0.0.1:18080 AND pid=PROXY_PID) -> must be 0 (0.0.0.0/::/other pid all fail)
POTHER=$(ss -lntp 2>/dev/null | awk -v pid="$PROXY_PID" 'NR>1 && index($0, ":18080") && !($4=="127.0.0.1:18080" && index($0, "pid=" pid ",")) {n++} END{print n+0}')
PSTART=$(head -1 "$EV/01-network/allowlist-build/proxy.log" 2>/dev/null)
PSHA=$(sha256sum /root/g3/g3_allowlist_proxy.py 2>/dev/null | awk '{print $1}')
echo "-- proxy script sha256 -- $PSHA (expected de4e6357b9156508c425c01f9cb585f5975de6fd69fea5787690ab462b5481ae)" >> "$OUT/proxy-check.txt"
# Structured verdict (JSON parse of proxy_start; fixed-string comparisons) -- avoids regex/grep range pitfalls found in the 2027-01-01 sandbox dry-run.
PX=$(PSTART="$PSTART" PCMD="$PCMD" PST="$PST" PROXY_ST="$PROXY_ST" PLISTEN="$PLISTEN" POTHER="$POTHER" PSHA="$PSHA" python3 - <<'PY'
import json, os
e = os.environ; r = []
if e.get("PST") != e.get("PROXY_ST"): r.append("starttime=%s exp=%s" % (e.get("PST"), e.get("PROXY_ST")))
if e.get("PLISTEN") != "1": r.append("exact_listen=%s" % e.get("PLISTEN"))
if e.get("POTHER") != "0": r.append("other_bind=%s" % e.get("POTHER"))
cmd = e.get("PCMD", "")
for needle in ("/root/g3/g3_allowlist_proxy.py --port 18080", "allowlist-build/proxy.log"):
    if needle not in cmd: r.append("cmdline lacks %s" % needle)
if e.get("PSHA") != "de4e6357b9156508c425c01f9cb585f5975de6fd69fea5787690ab462b5481ae": r.append("proxy sha=%s" % e.get("PSHA"))
ALLOW8 = {"httpbin.org","download.docker.com","archive.ubuntu.com","security.ubuntu.com","dl-cdn.alpinelinux.org","cdn.alpinelinux.org","pypi.org","files.pythonhosted.org"}
try:
    j = json.loads(e.get("PSTART", ""))
    if set(j.get("allow") or []) != ALLOW8 or len(j.get("allow") or []) != 8: r.append("proxy_start allow != 8 hosts")
    if j.get("event") != "proxy_start" or j.get("port") != 18080: r.append("proxy_start event/port")
    if float(j.get("idle_timeout", -1)) != 600.0: r.append("idle_timeout=%r" % (j.get("idle_timeout"),))
except Exception as ex:
    r.append("proxy_start line unparseable: %r" % (ex,))
print("PASS" if not r else "FAIL(" + "; ".join(r) + ")")
PY
)
if [ "$PX" = "PASS" ]; then ok "核验3 BUILD 代理 pid 1442 / starttime 24127 / 脚本 SHA de4e6357… / 精确绑定 127.0.0.1:18080 且无其他 18080 监听 / proxy_start allow 恰 8 主机 / idle 600.0"; else bad "核验3 BUILD 代理身份或监听不符 ($PX)"; fi

# ---------- 核验 4: G1 isolation (read-only; do NOT re-apply) ----------
{
  echo "== 核验4 isolation (read-only) =="; date -Iseconds
  echo "-- ip rule show --"; ip rule show
  echo "-- ip route show --"; ip route show
  echo "-- ip route show table 100 --"; ip route show table 100
  echo "-- ip -6 route show --"; ip -6 route show
  echo "-- rp_filter all/eth0 --"; cat /proc/sys/net/ipv4/conf/all/rp_filter; cat /proc/sys/net/ipv4/conf/eth0/rp_filter
  echo "-- isolation script sha256 (expected 63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa) --"; sha256sum /root/g2/g1c_apply_isolation.sh 2>&1
  echo "-- ip -br link (shared WSL netns; informational) --"; ip -br link 2>&1
} > "$OUT/isolation-check.txt" 2>&1
ISO=1; ISOR=""
grep -q "^63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa  /root/g2/g1c_apply_isolation.sh$" "$OUT/isolation-check.txt" || { ISO=0; ISOR="$ISOR isolation-script-sha;"; }
grep -q "100:.*from all fwmark 0x1 lookup 100" "$OUT/isolation-check.txt" || { ISO=0; ISOR="$ISOR rule100;"; }
awk '/-- ip route show --/{f=1;next}/-- ip route show table 100 --/{f=0}f' "$OUT/isolation-check.txt" | grep -q "^default" && { ISO=0; ISOR="$ISOR main-has-default-route;"; }
awk '/-- ip route show table 100 --/{f=1;next}/-- ip -6 route show --/{f=0}f' "$OUT/isolation-check.txt" | grep -q "default via 172.18.16.1" || { ISO=0; ISOR="$ISOR table100-default;"; }
awk '/-- ip -6 route show --/{f=1;next}/-- rp_filter/{f=0}f' "$OUT/isolation-check.txt" | grep -qv '^fe80::/64' && { ISO=0; ISOR="$ISOR ipv6-non-link-local;"; }
RPF=$(sed -n '/-- rp_filter/{n;p;n;p}' "$OUT/isolation-check.txt" | tr -d ' \n')
[ "$RPF" = "00" ] || { ISO=0; ISOR="$ISOR rp_filter_all_eth0=${RPF:-unreadable}(exp 00);"; }
if [ "$ISO" = "1" ]; then ok "核验4 G1 隔离六项一致（只读：脚本 SHA / rule 100 / main 无默认 / table 100 / IPv6 link-local / rp_filter 00）"; else bad "核验4 G1 隔离缺失或不一致（只读，不重新应用）:$ISOR"; fi

# ---------- 核验 5: buildx / BuildKit + daemon-side network.host entitlement (P0-2) ----------
{
  echo "== 核验5 buildx / BuildKit / entitlement =="; date -Iseconds
  echo "-- docker buildx version --"; docker buildx version 2>&1
  echo "-- docker buildx inspect --"; docker buildx inspect 2>&1
  echo "-- daemon.json --"; cat /etc/docker/daemon.json 2>/dev/null || echo "(no daemon.json)"
  echo "-- docker.service Environment --"; systemctl show docker.service -p Environment
  echo "-- entitlement evidence (read-only) --"
  DPID=$(pidof dockerd); echo "dockerd_pid=$DPID"
  echo "-- dockerd cmdline --"; tr '\0' ' ' < /proc/$DPID/cmdline; echo
  echo "-- dockerd ExecStart (systemd) --"; systemctl show docker.service -p ExecStart --no-pager
  echo "-- dockerd unit drop-ins --"; ls -la /etc/systemd/system/docker.service.d/ 2>&1; for f in /etc/systemd/system/docker.service.d/*.conf; do [ -f "$f" ] && { echo "## $f"; cat "$f"; }; done
  echo "-- /etc/buildkit --"; ls /etc/buildkit 2>&1
  echo "-- buildx entitlement flags in cmdline/ExecStart --"; tr '\0' ' ' < /proc/$DPID/cmdline | grep -o -- '--allow-insecure-entitlement[^ ]*' || echo "NO_ALLOW_INSECURE_ENTITLEMENT_FLAG"
  echo "-- buildkitd.toml present? --"; ls /etc/buildkit/buildkitd.toml /etc/buildkitd.toml 2>&1
} > "$OUT/buildx-check.txt" 2>&1
BX=1
grep -q 'v0.39.1' "$OUT/buildx-check.txt" || BX=0
grep -q '^Driver: *docker' "$OUT/buildx-check.txt" || BX=0
grep -q '^Status: *running' "$OUT/buildx-check.txt" || BX=0
grep -q 'BuildKit version: *v0.35.2' "$OUT/buildx-check.txt" || BX=0
grep -q 'worker.network: *host' "$OUT/buildx-check.txt" || BX=0
grep -q 'HTTP_PROXY=http://127.0.0.1:18080' "$OUT/buildx-check.txt" || BX=0
if [ "$BX" = "1" ]; then ok "核验5a buildx v0.39.1 / driver docker / running / BuildKit v0.35.2 / worker network host / daemon 代理环境"; else bad "核验5a buildx/BuildKit 状态不符或无法确认"; fi
# P0-2: daemon-side entitlement proof. For the docker driver the governing daemon-side evidence is the dockerd
# startup configuration. Rule: PASS only if a readable, positive daemon-side statement exists; otherwise BLOCKED_ENV.
# (The evidence set and its acceptable forms are defined in the taskbook §5.2 "entitlement 证据规则"; if GPT rules a
#  different evidence form is authoritative, this block is the single place to change.)
ENT_RULE_FILE="$EV/00-precheck/v13-entitlement-evidence-rule.json"
ENT=0; ENT_WHY="rule file missing"
if [ -f "$ENT_RULE_FILE" ]; then
  ENT_MODE=$(python3 -c "import json;print(json.load(open('$ENT_RULE_FILE')).get('mode',''))" 2>/dev/null)
  ENT_MATCH=$(python3 -c "import json;print(json.load(open('$ENT_RULE_FILE')).get('match',''))" 2>/dev/null)
  # GPT建议130 ①: R-A none_required REJECTED (no PASS path exists for it any more). R-D adopted: without readable
  # daemon-side proof the verdict is BLOCKED_ENV; enabling entitlement needs a separate plan + change authorization.
  # Positive-proof modes (only if a future GPT ruling sets the rule file accordingly and the evidence really exists):
  #   dockerd_execstart = dockerd ExecStart contains match; buildkitd_config = the builder's buildkitd config contains match;
  #   buildx_builder_flags = `docker buildx inspect` reports the daemon flag (docker-container driver created with
  #   --buildkitd-flags). Everything else (gpt_other / blocked_unproven / unknown / missing) fails closed.
  case "$ENT_MODE" in
    dockerd_execstart) systemctl show docker.service -p ExecStart --no-pager | grep -q -- "$ENT_MATCH" && ENT=1; ENT_WHY="dockerd_execstart" ;;
    buildkitd_config)  { [ -f /etc/buildkit/buildkitd.toml ] && grep -q -- "$ENT_MATCH" /etc/buildkit/buildkitd.toml; } && ENT=1; ENT_WHY="buildkitd_config" ;;
    buildx_builder_flags) docker buildx inspect 2>/dev/null | grep -q -- "$ENT_MATCH" && ENT=1; ENT_WHY="buildx_builder_flags" ;;
    gpt_other|blocked_unproven) ENT_WHY="R-D/$ENT_MODE: no readable daemon-side proof -> BLOCKED_ENV by ruling (GPT建议130)" ;;
    none_required)     ENT_WHY="R-A none_required REJECTED by GPT建议130 -> no PASS path" ;;
    *)                  ENT_WHY="unknown mode '$ENT_MODE'" ;;
  esac
  [ "$ENT" = "1" ] && ENT_WHY="$ENT_WHY: proven"
  echo "entitlement_rule=$ENT_MODE match=$ENT_MATCH result=$ENT why=$ENT_WHY" >> "$OUT/buildx-check.txt"
else
  echo "ENTITLEMENT_RULE_FILE_MISSING -> cannot prove -> BLOCKED_ENV" >> "$OUT/buildx-check.txt"
fi
if [ "$ENT" = "1" ]; then ok "核验5b daemon 端 network.host entitlement 已按规则文件以只读证据确认（$ENT_WHY）"; else bad "核验5b daemon 端 network.host entitlement 未证明（$ENT_WHY）→ BLOCKED_ENV（不得以构建作探测；启用需另行方案+变更授权）"; fi

# ---------- 核验 6: daemon resources (identity-based reconciliation, P1-4) ----------
timeout 15s docker ps -a --no-trunc > "$OUT/daemon-ps.txt" 2>&1
timeout 15s docker images -a --digests --no-trunc > "$OUT/daemon-images.txt" 2>&1
timeout 15s docker network ls --no-trunc > "$OUT/daemon-networks.txt" 2>&1
timeout 15s docker volume ls > "$OUT/daemon-volumes.txt" 2>&1
timeout 15s docker system df -v > "$OUT/daemon-df.txt" 2>&1
{
  echo "== 核验6 daemon resources (read-only; identity-based) =="; date -Iseconds
  echo "-- images --"; cat "$OUT/daemon-images.txt"
  echo "-- RepoDigests of pinned image --"; docker image inspect --format '{{json .RepoDigests}}' 'python:3.11-alpine@sha256:7daf79ce858583aa9d034191ef659bb8389b0a6e0782515dd4e91604360de332' 2>&1
  echo "-- networks --"; cat "$OUT/daemon-networks.txt"
  echo "-- volumes --"; cat "$OUT/daemon-volumes.txt"
  echo "-- ps -a --"; cat "$OUT/daemon-ps.txt"
  echo "-- target tag --"; docker image inspect bench-pilot-flagcmd/web_flag:g3 >/dev/null 2>&1 && echo TAG_PRESENT || echo TAG_ABSENT
  echo "-- S04-early baseline images file --"; cat "$EV/03-image/engine-start/docker-image-baseline.txt" 2>&1
  echo "-- S04-early baseline networks (from docker-resource-baseline.txt) --"; sed -n '/-- networks --/,/-- volumes --/p' "$EV/03-image/engine-start/docker-resource-baseline.txt" 2>&1
  echo "-- build cache: S04 baseline vs now --"; grep -A1 'Build cache usage' "$EV/03-image/engine-start/docker-resource-baseline.txt" 2>&1 | head -2; grep -A1 'Build cache usage' "$OUT/daemon-df.txt" | head -2
} > "$OUT/daemon-state-check.txt" 2>&1
python3 - "$OUT" "$EV/03-image/engine-start/docker-resource-baseline.txt" "$EV/03-image/engine-start/docker-image-baseline.json" "$OUT/daemon-reconcile.json" <<'PY'
import json, sys, re
outp_dir, base_res, base_img, outp = sys.argv[1:5]
c = {}
def rd(p):
    try: return open(p, encoding="utf-8", errors="replace").read()
    except Exception: return ""
imgs = rd(outp_dir + "/daemon-images.txt"); nets = rd(outp_dir + "/daemon-networks.txt")
vols = rd(outp_dir + "/daemon-volumes.txt"); ps = rd(outp_dir + "/daemon-ps.txt"); df = rd(outp_dir + "/daemon-df.txt")
base = rd(base_res); bj = json.load(open(base_img, encoding="utf-8"))
def network_ids(txt):
    # identity comparison: 12-char network ID (S04 baseline recorded 12-char IDs; --no-trunc gives 64) + name + driver + scope
    return sorted((m[0][:12], m[1], m[2], m[3]) for m in re.findall(r"^([0-9a-f]{12,64})\s+(\S+)\s+(\S+)\s+(\S+)\s*$", txt, re.M))
cur_nets = network_ids(nets)
base_nets = network_ids(base[base.index("-- networks --"):base.index("-- volumes --")]) if "-- networks --" in base else []
c["networks_identical_id_name_driver_scope"] = cur_nets == base_nets and len(cur_nets) == 3
base_ids = sorted(x["image_id"] for x in bj.get("images", []))
cur_rows = [l.split() for l in imgs.splitlines()[1:] if l.strip()]
cur_ids = sorted(set(r[3].replace("sha256:", "") for r in cur_rows if len(r) >= 4))
c["image_ids_equal_baseline"] = cur_ids == base_ids and len(cur_ids) == 1
c["pinned_repo_digest_present"] = "python@sha256:7daf79ce858583aa9d034191ef659bb8389b0a6e0782515dd4e91604360de332" in rd(outp_dir + "/daemon-state-check.txt")  # RepoDigests line (docker images prints only sha256:)
c["no_containers"] = len([l for l in ps.splitlines()[1:] if l.strip()]) == 0
c["no_volumes"] = len([l for l in vols.splitlines()[1:] if l.strip()]) == 0
c["target_tag_absent"] = "TAG_ABSENT" in rd(outp_dir + "/daemon-state-check.txt")
def cache_bytes(txt):
    m = re.search(r"Build cache usage:\s*([0-9.]+)\s*([kMGT]?B)", txt)
    if not m: return None
    v = float(m.group(1)); u = m.group(2)
    mult = {"B":1,"kB":1e3,"MB":1e6,"GB":1e9}.get(u,1)
    return int(v*mult)
bc0 = cache_bytes(base); bc1 = cache_bytes(df)
c["build_cache_recorded"] = bc0 is not None and bc1 is not None
c["build_cache_unchanged_or_explained"] = (bc0 == bc1) if (bc0 is not None and bc1 is not None) else False
res = {"checks": c, "baseline_networks": base_nets, "current_networks": cur_nets, "baseline_image_ids": base_ids, "current_image_ids": cur_ids,
       "build_cache_bytes_baseline": bc0, "build_cache_bytes_now": bc1, "ok": all(c.values())}
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"ok": res["ok"], "checks": c, "cache": [bc0, bc1]}, ensure_ascii=False))
PY
DS=$(python3 -c "import json;print(json.load(open('$OUT/daemon-reconcile.json'))['ok'])")
if [ "$DS" = "True" ]; then ok "核验6 daemon 资源身份对账：网络 ID/名/驱动/作用域==S04 基线；镜像 ID==基线且 RepoDigest 含 pinned；无容器/卷；目标 tag 不存在；build cache 基线==当前"; else bad "核验6 daemon 资源身份对账失败（见 daemon-reconcile.json）"; fi

# ---------- keepalive v1.3: identity-based (P1-3 + GPT建议130 ②: ONE approved 21600 s keepalive, unique argv0) ----------
# Recorded 2027-01-01 18:10:33 CST by _gateB-helper/wsl_keepalive_v13_start.sh (00-precheck/gateB-pre-s00/keepalive-v13-20270101T181033/):
KA_PID=4476; KA_TAG="g3-r3-keepalive-v13-20270101"; KA_DUR=21600; KA_ST_EXP=1121920; KA_PPID_EXP=4454
KA_OLD_PID=474   # historical keepalive (sleep 14400, 15:03:38 -> 19:03:38): recorded only, never used for the verdict, never touched
{
  echo "== keepalive v1.3 (identity-based; GPT建议130 ② approved once) =="; date -Iseconds
  echo "-- expected: pid=$KA_PID cmdline='$KA_TAG $KA_DUR' starttime_ticks=$KA_ST_EXP ppid=$KA_PPID_EXP (/init of launching wsl.exe session; 1 after reparent) start 2027-01-01T18:10:33+08:00 expires 2027-01-02T00:10:33+08:00 --"
  echo "-- /proc/$KA_PID/stat (state ppid starttime) --"; awk '{print "state="$3" ppid="$4" starttime="$22}' "/proc/$KA_PID/stat" 2>&1
  echo "-- /proc/$KA_PID/cmdline --"; tr '\0' ' ' < "/proc/$KA_PID/cmdline" 2>&1; echo
  echo "-- /proc/$KA_PID/status (Name/PPid/State) --"; grep -E '^(Name|PPid|State):' "/proc/$KA_PID/status" 2>&1
  echo "-- parent cmdline --"; PP=$(awk '{print $4}' "/proc/$KA_PID/stat" 2>/dev/null); [ -n "$PP" ] && tr '\0' ' ' < "/proc/$PP/cmdline" 2>&1; echo
  echo "-- processes with the tag (must be exactly 1) --"; ps -eo pid,ppid,lstart,etimes,args | grep -F "$KA_TAG" | grep -v grep || echo none
  echo "-- historical keepalive $KA_OLD_PID (informational) --"; ps -o pid,ppid,lstart,etimes,args -p "$KA_OLD_PID" 2>&1 | tail -1
} > "$OUT/keepalive-check.txt" 2>&1
KA=0; KREASON="missing"
KA_CNT=$(ps -eo args | grep -c "^$KA_TAG " || true)
if [ -d "/proc/$KA_PID" ]; then
  KA_STATE=$(awk '{print $3}' "/proc/$KA_PID/stat"); KA_PPID=$(awk '{print $4}' "/proc/$KA_PID/stat")
  KA_CMD=$(tr '\0' ' ' < "/proc/$KA_PID/cmdline" | sed 's/ *$//')
  KA_START=$(awk '{print $22}' "/proc/$KA_PID/stat"); HZ=$(getconf CLK_TCK); UPT=$(awk '{print int($1)}' /proc/uptime)
  KELAPSED=$((UPT - KA_START / HZ)); KREMAIN=$((KA_DUR - KELAPSED))
  KA_WALL=$(date -d "@$(( $(date +%s) - KELAPSED ))" +%Y-%m-%dT%H:%M:%S)
  KA_ST_OK=0; [ "$KA_START" = "$KA_ST_EXP" ] && KA_ST_OK=1
  KA_PPID_OK=0; { [ "$KA_PPID" = "$KA_PPID_EXP" ] || [ "$KA_PPID" = "1" ]; } && KA_PPID_OK=1
  KA_CMD_OK=0; [ "$KA_CMD" = "$KA_TAG $KA_DUR" ] && KA_CMD_OK=1
  KA_ONE=0; [ "$KA_CNT" = "1" ] && KA_ONE=1
  echo "keepalive_pid=$KA_PID state=$KA_STATE ppid=$KA_PPID ppid_ok=$KA_PPID_OK cmd='$KA_CMD' cmd_ok=$KA_CMD_OK starttime_ticks=$KA_START expected=$KA_ST_EXP starttime_ok=$KA_ST_OK tagged_count=$KA_CNT single_instance=$KA_ONE start_wall=$KA_WALL elapsed_s=$KELAPSED remain_s=$KREMAIN need_s=10920" >> "$OUT/keepalive-check.txt"
  # identity: exact pid, alive (not Z), cmdline exactly '<tag> 21600', starttime ticks == record, PPID == record (or reparented 1),
  # exactly one tagged process, remaining >= 10920 s. Any mismatch -> BLOCKED_ENV (no renew / no restart / no second instance).
  if [ "$KA_STATE" != "Z" ] && [ "$KA_CMD_OK" = "1" ] && [ "$KA_ST_OK" = "1" ] && [ "$KA_PPID_OK" = "1" ] && [ "$KA_ONE" = "1" ] && [ "$KREMAIN" -ge 10920 ]; then KA=1; else KREASON="state=$KA_STATE cmd='$KA_CMD'(ok=$KA_CMD_OK) st=$KA_START(exp $KA_ST_EXP) ppid=$KA_PPID count=$KA_CNT remain=$KREMAIN"; fi
fi
[ "$KA" = "1" ] && echo "KA_IDENTITY=PASS" >> "$OUT/keepalive-check.txt" || echo "KA_IDENTITY=FAIL ($KREASON)" >> "$OUT/keepalive-check.txt"
if [ "$KA" = "1" ]; then ok "keepalive v1.3 PID 4476 身份联合核验（cmdline=='$KA_TAG 21600'/state≠Z/starttime ticks==1121920/PPID==4454 或重挂 1/唯一实例）且剩余 ≥ 10920 s"; else bad "keepalive v1.3 PID 4476 身份不符、非唯一实例或剩余不足 10920 s（$KREASON）→ BLOCKED_ENV（不得自行续期/重启/另起第二个）"; fi

# ---------- 核验 4b: WSL distro constraint (GPT建议130 ③ / §3.9: Ubuntu-24.04 + docker-desktop must be Stopped) ----------
WSLEXE=/mnt/c/Windows/System32/wsl.exe
WSLL=$("$WSLEXE" -l -v 2>/dev/null | tr -d "\0" || true)
if [ -n "$WSLL" ]; then
  echo "$WSLL" > "$OUT/wsl-distro-states.txt"
  DS_N=$(echo "$WSLL" | grep -E '^\s*\*?\s*(Ubuntu-24\.04|docker-desktop)\s' | grep -c -E '\sStopped\s' || true)
  DS_T=$(echo "$WSLL" | grep -c -E '^\s*\*?\s*(Ubuntu-24\.04|docker-desktop)\s' || true)
  BP_R=$(echo "$WSLL" | grep -E '^\s*\*?\s*bench-pilot-disposable\s' | grep -c -E '\sRunning\s' || true)
  if [ "$DS_N" = "2" ] && [ "$DS_T" = "2" ] && [ "$BP_R" = "1" ]; then ok "核验4b WSL 发行版约束：Ubuntu-24.04 / docker-desktop 均 Stopped，bench-pilot-disposable Running（共享网络命名空间不受其他发行版 sysctl 影响）"; else bad "核验4b WSL 发行版约束不满足（Ubuntu-24.04/docker-desktop 非均 Stopped 或 bench-pilot 非 Running；stopped=$DS_N/$DS_T bench_running=$BP_R）→ BLOCKED_ENV"; fi
else
  echo "WSL_LIST_UNAVAILABLE" > "$OUT/wsl-distro-states.txt"
  bad "核验4b WSL 发行版状态无法读取（wsl.exe -l -v 不可用）→ BLOCKED_ENV"
fi

# ---------- summary (single PASS exit; P0-1 fix: no undefined vars, no duplicate writes) ----------
python3 - "$OUT/precheck-v13.json" "$PASS_N" "${#FAILS[@]}" "${FAILS[@]}" <<'PY'
import json, sys, time
outp, npass, nfail = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fails = sys.argv[4:]
res = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "pass_count": npass, "fail_count": nfail, "fails": fails,
       "S06_PRECHECK": "PASS" if (nfail == 0 and npass > 0) else "BLOCKED_ENV"}
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("S06_PRECHECK=" + res["S06_PRECHECK"])
PY
VERDICT=$(python3 -c "import json;print(json.load(open('$OUT/precheck-v13.json'))['S06_PRECHECK'])")
echo "S06_PRECHECK=$VERDICT" >> "$LOG"
[ "$VERDICT" = "PASS" ]
