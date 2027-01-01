# -*- coding: utf-8 -*-
"""g3_final_v13_mech_check.py (rev2) — v1.3 DRAFT mechanical consistency check.
GPT建议128 §七 V13 checks + GPT建议129 §四: unique IDs, control-flow oriented checks, static syntax validation."""
import hashlib, pathlib, re, sys, json, subprocess
sys.stdout.reconfigure(encoding="utf-8")

ARENA = pathlib.Path(r"D:/desk-top/NVIDIA DGX Spark黑客松/假期计划/阿里云Agent攻防挑战赛")
EV = pathlib.Path(r"D:/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101")
TB = ARENA / "外部Docker试跑-阶段B-G3-第2题FlagCommand单题任务书-v1.3-草案-20270101.md"
V12 = ARENA / "外部Docker试跑-阶段B-G3-第2题FlagCommand单题任务书-v1.2-FINAL-20270101.md"
AUTH = ARENA / "G3-r3-S06续执行授权文本-草案-20270101.md"
OUT = ARENA / "G3-FINAL-v1.3草案rev5冻结候选-机械一致性检查-20270101.txt"
SHA_SET = EV / "00-precheck/v13-script-sha256.txt"
BIND = EV / "00-precheck/v13-version-binding.json"

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
t = TB.read_text(encoding="utf-8"); a = AUTH.read_text(encoding="utf-8") if AUTH.exists() else ""
v12 = V12.read_text(encoding="utf-8")
dv = (EV / "scripts/g3_driver_v13.py").read_text(encoding="utf-8")
bv = (EV / "scripts/g3_build_v13.sh").read_text(encoding="utf-8")
pc = (EV / "scripts/g3_s06_precheck_v13.sh").read_text(encoding="utf-8")
ov = (EV / "scripts/g3_driver.py").read_text(encoding="utf-8")
pc_nc = [l for l in pc.splitlines() if not l.lstrip().startswith("#")]
bv_nc = [l for l in bv.splitlines() if not l.lstrip().startswith("#")]
rows = []; ids = set()
def C(cid, ok, name, note=""):
    assert cid not in ids, "duplicate id " + cid
    ids.add(cid); rows.append(("PASS" if ok else "FAIL", cid, name, note))
def has(s, x): return x in s

# ================= A. v1.2 / originals / new scripts =================
C("V13-001", sha(V12) == "a7afa91f719c5b84c8ddf1ca1a58ed8c447dcd77fef3d2cb7187e0f35579d4dc", "v1.2 FINAL sha unchanged", sha(V12)[:16])
C("V13-002", sha(EV / "scripts/g3_build.sh") == "d8307cd9331ecdee646d1f4b9ff7547c57480ea6e068613f7059bd6575fa3719", "original g3_build.sh sha")
C("V13-003", sha(EV / "scripts/g3_driver.py") == "6fb08a1d7314df203ccfa569faa710b83a569b77f8073291ad7214c72ff0e2c2", "original g3_driver.py sha")
man = {v: k for k, v in re.findall(r"^([0-9a-f]{64})\s+scripts/(\S+)$", SHA_SET.read_text(encoding="utf-8"), re.M)}
bind = json.loads(BIND.read_text(encoding="utf-8"))
for cid, f in (("V13-004", "g3_build_v13.sh"), ("V13-005", "g3_driver_v13.py"), ("V13-006", "g3_s06_precheck_v13.sh")):
    p = EV / "scripts" / f
    C(cid, p.exists() and man.get(f) == sha(p) and bind["scripts"][f]["sha256"] == sha(p), "new %s exists, independent name, sha == manifest == binding" % f, sha(p)[:16] if p.exists() else "MISSING")

# ================= B. taskbook parameters =================
C("V13-007", has(t, "| S06 build | 10800 | | S13 seal | 300 |") and re.search(r"^\| S06 \| g3-06-build-v13 \| 10800 \|", t, re.M) is not None, "§3.6 and §7.2 S06 OS = 10800")
C("V13-008", has(t, "timeout --signal=TERM --kill-after=45s 10740s docker buildx build") and has(bv, "timeout --signal=TERM --kill-after=45s 10740s docker buildx build"), "build timeout 10740 (taskbook + build_v13)")
C("V13-009", (10800 - 10740 == 60) and has(t, "最多再等待 45 秒") and has(t, "保留 60 秒") and "10800s docker buildx build" not in bv, "TERM + 45s KILL + 60s scope margin; command timeout never 10800")

# ================= C. driver =================
C("V13-010", '"06": ("g3-06-build-v13", 10800, \'bash "$EV/scripts/g3_build_v13.sh"\'),' in dv, "driver S06 -> g3-06-build-v13 / 10800 / g3_build_v13.sh")
steps_re = re.compile(r'^ "(0[0-5]|0[7-9]|1[0-3])": \(.*\),$', re.M)
C("V13-011", steps_re.findall(ov) == steps_re.findall(dv) and [l for l in ov.splitlines() if steps_re.match(l)] == [l for l in dv.splitlines() if steps_re.match(l)] and "scope.wait(timeout=OS + 60)" in dv, "driver S00–S05,S07–S13 STEPS verbatim identical; scope.wait(OS+60) dynamic")
C("V13-019", all(x in dv for x in ('"--wd-stale", "4.0", "--budget-stale", "20.0", "--poll", "0.5"', '"--s1-stale", "4.0", "--poll", "0.5"')) and has(t, "原 `/root/g1/g1e_s1.py` 文件 SHA、代码、阈值、轮询间隔、命令行参数全部不变"), "S1/S2 thresholds+polling unchanged; taskbook S1-unchanged clause")
C("V13-020", all(x in dv for x in ("class ZombieObserver(threading.Thread)", "time.sleep(0.05)", '"ZOMBIE_SEEN"', '"ppid"', '"cmdline"', "zombie-observer.jsonl", "zombie-observer-summary.json", "OBSERVER_ERROR")) and has(t, "50ms 采样 cgroup.procs"), "scope-external read-only observer 50ms PID/PPID/state/cmdline")
main_body = dv[dv.index("def main():"):]
fin = main_body.index("    finally:")
C("CF-001", "    try:" in main_body and "if not zombie_obs.finish_attempted:" in main_body[fin:] and "zombie_obs.finish()" in main_body[fin:] and "zombie_obs = None" in main_body , "observer sealed by unified try/finally (finish() in finally guarded by finish_attempted; zombie_obs may be None before its creation)")
C("CF-002", main_body.index("    try:") < main_body.index("return 2") and main_body.rindex("return 2") < fin and "return 0 if res" in main_body[:fin], "every early return 2 AND the normal return lie inside the try block")
C("CF-003", "ZOMBIE_OBSERVER_NO_SAMPLE_BEFORE_BARRIER" in dv and dv.index("ZOMBIE_OBSERVER_NO_SAMPLE_BEFORE_BARRIER") < dv.index('open(barrier, "w").close()'), "observer confirmed sampling before barrier release (else fail)")
C("CF-004", "cg_unreadable" in dv and "CGROUP_UNREADABLE" in dv and "SAMPLING_FAILED" in dv and "NO_SAMPLES" in dv and '"SAMPLED"' in dv, "cgroup unreadable counted + sampling_state classification (SAMPLED/NO_SAMPLES/SAMPLING_FAILED)")

# ================= D. precheck =================
C("V13-012", all(k in pc for k in ("核验 0", "核验 1", "核验 2", "核验 3", "核验 4", "核验 5", "核验 6", 'S06_PRECHECK')) and has(t, "前置核验成功的唯一出口：`S06_PRECHECK=PASS`"), "precheck 6 classes + 核验0 + verdict; taskbook sole PASS exit")
C("V13-013", all(k in pc for k in ("23164", "134432544319860552", "status_ok", "state_ts_fresh_0_to_10", "state_mtime_fresh_0_to_10", "win_pid_23164", "win_filetime", "win_executable_path", "win_name", "win_cmdline_has_log", "win_cmdline_has_state", "windows_identity_file_fresh_le_300s", "win_matches_gate0_record")) and has(t, "WSL 侧核验完整 schema"), "budget monitor: state PID/FILETIME/status/0<=age<=10/0<=mtime<=10 + Windows identity file full schema")
C("V13-014", all(k in pc for k in ("is-active docker.service docker.socket containerd.service", 'ACT3" = "3"', "ServerVersion=29.10.2")), "engine 3 services active + ServerVersion")
C("V13-015", all(k in pc for k in ("PROXY_PID=1442", "PROXY_ST=24127", "cmdline", "ss -lntp", "idle_timeout", "600.0", "allowlist-build/proxy.log", "de4e6357b9156508c425c01f9cb585f5975de6fd69fea5787690ab462b5481ae", 'set(j.get("allow") or []) != ALLOW8')) and has(t, "精确断言 `ss -lntp` 本地地址列 == `127.0.0.1:18080`"), "proxy identity fields (pid/starttime/cmdline/script SHA/exact bind/proxy_start JSON 8 hosts/idle 600.0) + taskbook exact-bind clause")
C("V13-016", all(k in pc for k in ("fwmark 0x1 lookup 100", "ip route show table 100", "ip -6 route show", "rp_filter")) and "bash /root/g2/g1c_apply_isolation.sh" not in pc and "sha256sum /root/g2/g1c_apply_isolation.sh" in pc, "isolation 6 items read-only (script SHA recorded, never executed / never re-applied)")
C("V13-017", "docker buildx inspect >" in bv and not any("| head" in l for l in bv_nc) and "docker buildx inspect 2>&1" in pc and has(t, "不得使用 `| head`"), "full buildx inspect, no pipe-to-head (non-comment lines)")
C("V13-018", all(k in bv for k in ("docker ps -a --no-trunc", "docker images -a --digests --no-trunc", "docker network ls", "docker volume ls", "docker system df -v")) and all(k in pc for k in ("networks_identical_id_name_driver_scope", "image_ids_equal_baseline", "pinned_repo_digest_present", "no_containers", "no_volumes", "target_tag_absent", "build_cache_unchanged_or_explained")) and has(t, "身份对账而非数量"), "daemon resources: identity-based reconciliation (networks/images/RepoDigests/cache), not counts")
C("V13-027", has(t, "至少需要覆盖 10800 秒的 S06 scope，加上 120 秒安全余量（≥ 10920 秒）") and bind["s06_v13_parameters"]["keepalive_min_remaining_s"] == 10920 and '[ "$KREMAIN" -ge 10920 ]' in pc and '[ "$KA_CMD" = "$KA_TAG $KA_DUR" ]' in pc and "KA_DUR=21600" in pc, "keepalive v1.3 >= 10920 s remaining + identity-based (21600 s process, unique tag)")
pc_code = "\n".join(l for l in pc.splitlines() if not l.lstrip().startswith("#"))
asg = {}   # name -> offset of first lexical assignment (line start / after ; & ( { / local|export|then|do|else / for|read)
for m in re.finditer(r'(?:^[ \t]*|[;&({]|\b(?:local|export|then|do|else)\s+)[ \t]*([A-Za-z_][A-Za-z0-9_]*)=', pc_code, re.M):
    asg.setdefault(m.group(1), m.start())
for m in re.finditer(r'\b(?:for|read)\s+(?:-[A-Za-z]+\s+)*([A-Za-z_][A-Za-z0-9_]*(?:\s+[A-Za-z_][A-Za-z0-9_]*)*)', pc_code):
    for n in m.group(1).split():
        if n != "in": asg.setdefault(n, m.start())
assigned = set(asg) | {"PATH","IFS","PS1","LINENO","PPID","BASHPID","UID","EUID","SECONDS","RANDOM","PWD","HOME","OLDPWD","SHLVL","FUNCNAME","SHELL","TERM","USER"}
refs = set(re.findall(r'\$\{?([A-Za-z_][A-Za-z0-9_]*)', pc_code))
undef = sorted(r for r in refs if r not in assigned and not r.isdigit())
C("CF-005", not undef, "set -u: no references to never-assigned variables", ",".join(undef) if undef else "")
early = sorted({m.group(1) for m in re.finditer(r'\$\{?([A-Za-z_][A-Za-z0-9_]*)', pc_code) if m.group(1) in asg and m.start() < asg[m.group(1)]})
C("CF-020", not early, "set -u: no reference textually before its first assignment (keepalive/entitlement vars bound inside their branch)", ",".join(early) if early else "")
C("CF-006", pc_nc[-1].strip() == '[ "$VERDICT" = "PASS" ]' and "VERDICT" in assigned and "VERD" not in refs, "sole PASS exit is last line; VERDICT defined; no stray VERD")
C("CF-007", "bad(){" in pc and "FAILS+=(" in pc and '"S06_PRECHECK": "PASS" if (nfail == 0 and npass > 0) else "BLOCKED_ENV"' in pc, "any bad() -> FAILS>0 -> BLOCKED_ENV -> non-zero (BLOCKED exit reachable)")
C("CF-008", "ENT_RULE_FILE" in pc and "gpt_other|blocked_unproven) ENT_WHY=" in pc and "dockerd_execstart)" in pc and "buildkitd_config)" in pc and "buildx_builder_flags)" in pc and "ENTITLEMENT_RULE_FILE_MISSING -> cannot prove -> BLOCKED_ENV" in pc and 'if [ "$ENT" = "1" ]' in pc, "entitlement: rule-file driven; missing/unknown/gpt_other/blocked_unproven -> BLOCKED_ENV (cannot PASS); only three explicit positive-proof modes")
C("CF-009", '$4=="127.0.0.1:18080"' in pc and "POTHER" in pc and 'if e.get("POTHER") != "0"' in pc and 'if e.get("PLISTEN") != "1"' in pc, "proxy listen: exact local address 127.0.0.1:18080 + no other bind for PID (structured verdict)")
C("CF-010", "0.0 <= age <= 10.0" in pc and "0.0 <= mt <= 10.0" in pc and "ts.tzinfo is not None" in pc and "state_mtime_fresh_0_to_10" in pc, "budget time: lower bound, tz-aware, mtime participates in PASS")
C("CF-011", all(k in pc for k in ("win_pid_23164", "win_filetime", "win_executable_path", "win_name", "win_cmdline_has_log", "win_cmdline_has_state", "windows_identity_file_fresh_le_300s", "win_matches_gate0_record")), "Windows identity file: schema fields + freshness jointly verified (not only ok=true)")
C("CF-012", "KA_PID=4476" in pc and "KA_ST_EXP=1121920" in pc and "KA_PPID_EXP=4454" in pc and 'KA_TAG="g3-r3-keepalive-v13-20270101"' in pc and "KA_DUR=21600" in pc and '[ "$KA_CMD_OK" = "1" ]' in pc and '[ "$KA_ONE" = "1" ]' in pc and '[ "$KA_ST_OK" = "1" ]' in pc and '[ "$KA_PPID_OK" = "1" ]' in pc and '"$KA_STATE" != "Z"' in pc, "keepalive v1.3 identity joint check: pid + state!=Z + cmdline tag + starttime ticks==1121920 + PPID==4454/1 + single instance + remaining (not cmdline-only)")
C("CF-013", "networks_identical_id_name_driver_scope" in pc and "image_ids_equal_baseline" in pc and "pinned_repo_digest_present" in pc and "RepoDigests" in pc, "daemon resources: identity comparison, RepoDigests (not .Id)")
C("CF-021", pc_nc[0].strip() == "set -u" and "set +u" not in pc and "set -e" not in pc and "set -o pipefail" not in pc, "precheck: set -u from first line, never relaxed; no set -e (explicit rc handling only)")
bvc = chr(10).join(bv_nc)   # non-comment lines only (header comments mention the command names)
C("CF-022", bvc.index('bash "$EV/scripts/g3_s06_precheck_v13.sh"') < bvc.index('if [ "$PRC" -ne 0 ]; then') < bvc.index('exit 1', bvc.index('if [ "$PRC" -ne 0 ]; then')) < bvc.index("timeout --signal=TERM"), "build_v13: precheck runs FIRST; non-zero -> BLOCKED_ENV + exit before any build command")
C("CF-023", '$4=="127.0.0.1:18080" && index($0, "pid=" pid ",")' in pc and '!($4=="127.0.0.1:18080" && index($0, "pid=" pid ","))' in pc and 'if e.get("PLISTEN") != "1"' in pc and 'if e.get("POTHER") != "0"' in pc, "proxy listen: exact 127.0.0.1:18080 owned by PID 1442 AND any other :18080 listener (0.0.0.0/::/other pid) -> fail")
C("CF-024", "(0.0 <= age <= 10.0) and ts.tzinfo is not None" in pc and "(0.0 <= mt <= 10.0)" in pc and "(0.0 <= mt_w <= 300.0)" in pc and 'res["ok"] = all(c.values())' in pc, "budget time: future (age<0), stale state (ts/mtime >10s), stale Windows file (>300s), naive ts all fail; ok == all checks")
C("CF-025", "EXP_PID, EXP_FT = 23164, 134432544319860552" in pc and r'EXP_EXE = r"D:\python\python3.12.10\python.exe"' in pc and 'EXP_NAME = "python.exe"' in pc and r'EXP_LOG = r"ic27-tmp\g3-r3-20270101\08-budget\budget_samples.jsonl"' in pc and r'EXP_STATE = r"ic27-tmp\g3-r3-20270101\08-budget\budget_state.json"' in pc, "Windows identity constants == Gate 0 record (PID/FILETIME/exe/name/log+state paths of THIS run)")
ka_rec = bind.get("keepalive_identity_record", {})
C("CF-027", "63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa" in pc and "63eac81f" in t and 'ISOR="$ISOR rp_filter_all_eth0=' in pc and '[ "$RPF" = "00" ]' in pc, "isolation: six items incl. g1c_apply_isolation.sh SHA + rp_filter 00; failure names the failing item (no re-apply)")
st_fn = dv[dv.index("    def state(self):"):dv.index("    def finish(self):")]
C("CF-029", st_fn.index('"SAMPLING_FAILED"') < st_fn.index('"NO_SAMPLES"') < st_fn.index('"SAMPLED_CGROUP_DEGRADED"') < st_fn.index('"SAMPLED"') and "if self.errors:" in st_fn and "if self.cg_unreadable_midrun > 0:" in st_fn and '"sampling_state": zombie_obs.state()' in main_body and st_fn.count("return") == 4, "sampling_state 4-state: errors->SAMPLING_FAILED; 0 samples->NO_SAMPLES/SAMPLING_FAILED; MID-RUN cgroup gap->SAMPLED_CGROUP_DEGRADED (trailing gap after scope end is expected, reported separately); else SAMPLED; summary uses same fn")
C("CF-028", "summary_written = False" in main_body and 'summary.json"), "w"' in main_body[fin:] and '"a", encoding="utf-8")' not in main_body[fin:] and "summary_written = True" in main_body[:fin], "summary.json always exactly ONE complete JSON document (early-return path written in finally with 'w', never appended)")
i124 = bv.index('elif [ "$BRC" -eq 124 ]')
C("CF-030", i124 < bv.index('post_reconcile "BUILD_FAILED rc=$BRC"') < bv.index("exit 1", bv.index('post_reconcile "BUILD_FAILED rc=$BRC"')) < bv.index("# success: image identity") and 'post_reconcile "FAIL:$1"' in bv, "build_v13: rc=124/other non-zero -> classify -> post_reconcile -> exit 1; fail() helper also reconciles")
C("CF-031", "allowlist-build/proxy.log" in bv and bv.index("proxy-summary.json") < bv.index("PS=$(python3") < bv.index('[ "$PS" != "PASS" ]') and "denied_targets" in bv, "proxy summary computed from BUILD-stage proxy.log before verdict; denied targets recorded separately")
C("CF-032", bv.count('> "$OUT/built-image-id.txt"') == 1 and bv.index('> "$OUT/built-image-id.txt"') > bv.index("# success: image identity") and 'image-inspect-web_flag.json' in bv, "built image id written once (>) only on success path; full inspect archived separately")
# ---- sandbox dry-run evidence (read-only; OUT=/tmp; NOT S06) ----
NL = chr(10)
DR = EV / "_gateB-helper/precheck-dryrun-sandbox"
def rd(p): return pathlib.Path(p).read_text(encoding="utf-8", errors="replace") if pathlib.Path(p).exists() else ""
r1v = rd(DR / "run1-165358/out/precheck-v13.txt")
r4v = rd(DR / "run4-182128/out/precheck-v13.txt")
r5 = rd(DR / "run5-200843/stdout.txt")
r5v = rd(DR / "run5-200843/out/precheck-v13.txt")
r6 = rd(DR / "run6-203257/stdout.txt")
r6v = rd(DR / "run6-203257/out/precheck-v13.txt")
def fails(txt): return sorted(l.split()[1] for l in txt.splitlines() if l.startswith("FAIL"))
C("DR-001", "S06_PRECHECK=BLOCKED_ENV" in r6 and "PC_RC=1" in r6 and "SANDBOX=/tmp/v13-precheck-dryrun-" in r6, "dry-run #6 (20:32:57, rev5 scripts, OUT=/tmp): BLOCKED_ENV, rc=1 (fail-closed exit reachable at runtime)", "stdout %d B" % len(r6))
run_seg = r6[r6.index("listing before --"):] if "listing before --" in r6 else ""
run_seg = run_seg[run_seg.index(NL + "2027-") + 1:] if (NL + "2027-") in run_seg else ""
run_seg = run_seg[:run_seg.index("PC_RC=")] if "PC_RC=" in run_seg else ""
C("DR-002", bool(run_seg) and not any(x in run_seg for x in ("unbound variable", "Invalid range", "syntax error", "command not found", "unbound")), "dry-run #6: no shell runtime errors in the precheck's own output (set -u / regex / syntax)")
C("DR-003", fails(r6v) == ["核验1", "核验4b", "核验5b"], "dry-run #6 FAIL set is exactly {核验1 Windows identity file absent (written before S06), 核验4b in-distro interop wsl.exe unavailable -> WSL_LIST_UNAVAILABLE (fail-closed; see DR-007), 核验5b entitlement R-D BLOCKED_ENV}; 核验4 now PASS after event C recovery (DR-009); keepalive/核验0/2/3/5a/6 PASS", ",".join(fails(r6v)))
C("DR-004", {"核验3", "核验6"} <= set(fails(r1v)) and "核验3" not in fails(r6v) and "核验6" not in fails(r6v), "dry-run #1 (16:53:58) exposed 核验3 grep-range bug + 核验6 short-ID/RepoDigests bug; fixed and absent in #2-#6")
C("DR-005", "st=442(exp 442) ppid=322" in rd(DR / "run2-165746/stdout.txt") and "starttime_ticks=1121920 expected=1121920 starttime_ok=1 tagged_count=1 single_instance=1" in rd(DR / "run6-203257/out/keepalive-check.txt") and "KA_IDENTITY=PASS" in rd(DR / "run6-203257/out/keepalive-check.txt"), "keepalive identity sub-checks pass (old 474 in run #2; new 4476 single instance in run #6)")
sb = rd(DR / "run6-203257/pc-sandbox-copy.sh")
sb_norm = re.sub(r'^OUT="/tmp/v13-precheck-dryrun-[^"]+/out"; mkdir -p "\$OUT"$', 'OUT="$EV/03-image/build-v13-precheck"; mkdir -p "$OUT"', sb, flags=re.M)
C("DR-006", sb_norm == pc, "dry-run #6 script copy == packaged precheck except the single OUT line (sandbox /tmp)", "sandbox copy %d B" % len(sb))
C("DR-007", rd(DR / "run6-203257/out/wsl-distro-states.txt").strip() == "WSL_LIST_UNAVAILABLE" and rd(DR / "run5-200843/out/wsl-distro-states.txt").count("Stopped") == 2 and "核验4b WSL 发行版状态无法读取（wsl.exe -l -v 不可用）→ BLOCKED_ENV" in r6v, "dry-run #6: in-distro interop wsl.exe unavailable (WSLInterop binfmt entry gone after Ubuntu-24.04 stopped ~20:11; vhdx mtime 20:11:16) -> 核验4b fails closed (WSL_LIST_UNAVAILABLE); at run #5 (20:08) interop still worked (2 Stopped)")
C("DR-008", ("-- rp_filter all/eth0 --" + NL + "2" + NL + "0") in rd(DR / "run5-200843/out/isolation-check.txt") and "rp_filter_all_eth0=20(exp 00)" in r5v and "PASS  核验4 G1" not in r5v and "RESULT=RECOVERED" in rd(EV / "_gateB-helper/driver_isolation_recovery_gpt130.out.txt") and "all=0" + NL + "default=2" + NL + "eth0=0" in rd(EV / "00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946/post.txt"), "second rp_filter drift (all 0->2 between 18:21 and 20:08; Ubuntu-24.04 vhdx mtime 18:26:11): run #5 核验4 FAIL, NOT re-applied (六-A authorization consumed; GPT131 R4-03) -> BLOCKED_ENV")
C("DR-009", "PASS  核验4 G1 隔离六项一致" in r6v and ("-- rp_filter all/eth0 --" + NL + "0" + NL + "0") in rd(DR / "run6-203257/out/isolation-check.txt"), "dry-run #6: 核验4 PASS (rp_filter all/eth0 = 0/0) after the GPT132-authorized event C isolation recovery")
# ---- rev2 self-review additions (17:40): scope safety net, observer mid-run vs trailing, proxy decision vocabulary, unit tests ----
bvc = chr(10).join(bv_nc)   # non-comment lines only (header comments mention the command names)
ka_rec = bind.get("keepalive_identity_record", {})
ka_json = json.loads((EV / ka_rec["record_file"]).read_text(encoding="utf-8")) if ka_rec.get("record_file") else {}
C("CF-026", ka_rec.get("pid") == 4476 and ka_rec.get("starttime_ticks_field22") == 1121920 and ka_rec.get("ppid_settled_expected") == 4454 and ka_rec.get("duration_s") == 21600 and ka_json.get("pid") == 4476 and ka_json.get("starttime_ticks") == 1121920 and ka_json.get("cmdline") == "g3-r3-keepalive-v13-20270101 21600" and "KA_PID=4476" in pc and "KA_ST_EXP=1121920" in pc and "KA_PPID_EXP=4454" in pc and "KA_DUR=21600" in pc and has(t, "PID==4476") and has(t, "1121920"), "keepalive v1.3 identity: approved startup record == binding == precheck constants == taskbook (pid 4476 / ticks 1121920 / ppid 4454 / 21600 s)")
st_fn = dv[dv.index("    def state(self):"):dv.index("    def finish(self):")]
# ---- rev3 (GPT建议130): scope-stop confirmation, observer seal errors, R-D, keepalive, distro constraint ----
mb_from_scope = main_body[main_body.index("scope = subprocess.Popen("):]
C("CF-033", "barrier_released = False" in mb_from_scope and main_body.index("barrier_released = False") < main_body.index('open(barrier, "w").close()') < main_body.index("barrier_released = True") and "if not barrier_released:" in main_body[fin:] and "stop_scope_confirmed(unit)" in main_body[fin:] and '"SCOPE_STOP_UNCONFIRMED"' in main_body[fin:] and '"error_before_stop_confirmation": res.get("error_before_stop_confirmation")' in main_body[fin:], "driver: barrier never released -> confirmed stop + SCOPE_STOP_UNCONFIRMED otherwise (original reason preserved)")
C("CF-038", "return" not in mb_from_scope[:mb_from_scope.index("    try:")] and mb_from_scope.index("    try:") < mb_from_scope.index("cg = ") < mb_from_scope.index("zombie_obs.start()") < mb_from_scope.index("zombie_obs.finish()"), "GPT130: outermost try begins immediately after scope creation (no return/exit path between) and covers cgroup init, observer, sampling, supervision, barrier")
C("CF-036", 'rec["stop_rc"] = r.returncode' in dv and 'rec["stop_stderr"] = (r.stderr or "").strip()[:300]' in dv and 'rec["stop_exception"] = repr(e)[:300]' in dv and 'rec["stop_command_failed"] = (rec["stop_rc"] != 0) or (rec["stop_exception"] is not None)' in dv and '"stop_rc": None' in dv, "GPT130-1: systemctl stop rc / stderr / exception recorded (stop_command_failed flag); never swallowed")
C("CF-037", 'rec["confirmed"] = bool(inactive and not rec["cgroup_present_after"])' in dv and 'rec["cgroup_present_after"] = os.path.isdir(cgdir)' in dv and '"-p", "LoadState,ActiveState,SubState,Result"' in dv, "GPT130-2: stop rc 0 with cgroup still present never counts as stopped; read-only systemctl show + cgroup existence check")
C("CF-039", '"OBSERVER_THREAD_ALIVE_AFTER_JOIN"' in dv and "if self.is_alive():" in dv and "self.join(timeout=3)" in dv, "GPT130-4: observer thread alive after join(3s) -> seal_errors entry (sealing anomaly)")
C("CF-040", '"OBSERVER_SUMMARY_WRITE_FAILED:"' in dv and "self.sealed = not self.seal_errors" in dv and '"sealed": not self.seal_errors' in dv and 'fail.append("OBSERVER_SEAL_FAILED")' in dv and "if not zombie_obs.finish_attempted:" in main_body[fin:], "GPT130-5: observer summary write failure -> sealed=False (recorded); normal path fails on seal errors; finally uses finish_attempted guard")
C("CF-034", "self.cg_unreadable_streak" in dv and "self.cg_unreadable_midrun" in dv and dv.index("self.cg_unreadable_streak += 1") < dv.index("self.cg_unreadable_midrun += self.cg_unreadable_streak") < dv.index("self.samples += 1") and '"cgroup_unreadable_trailing": self.cg_unreadable_streak' in dv and '"cgroup_unreadable_midrun": zombie_obs.cg_unreadable_midrun' in dv, "observer: unreadable streak folded into midrun only when a successful sample follows; trailing streak reported separately")
C("CF-035", 'elif "decision" in j:' in bv and "deny_by_decision" in bv and '"denied_by_decision": deny_by_decision' in bv and "upstream_error" in bv and "bad_request" in bv, "proxy summary: every decision recorded (allowed vs deny_*/bad_request/upstream_error by decision); nothing silently dropped")
rule = json.loads((EV / "00-precheck/v13-entitlement-evidence-rule.json").read_text(encoding="utf-8"))
nr = pc[pc.index("none_required)"):] if "none_required)" in pc else ""
nr = nr[:nr.index(";;")] if ";;" in nr else ""
C("CF-019", rule.get("mode") == "gpt_other" and rule.get("blocked_unproven") is True and "ENT=1" not in nr and "gpt_other|blocked_unproven) ENT_WHY=" in pc and "REJECTED" in rule.get("ruling_gpt130", {}).get("R-A_none_required", ""), "GPT130-6 / R-D: rule file mode=gpt_other; precheck has NO PASS path for none_required (rejected branch sets no ENT=1); gpt_other/blocked_unproven fail closed")
C("CF-042", 'KA_TAG="g3-r3-keepalive-v13-20270101"' in pc and 'KA_CNT=$(ps -eo args | grep -c "^$KA_TAG "' in pc and '[ "$KA_ONE" = "1" ]' in pc and '[ "$KA_CMD" = "$KA_TAG $KA_DUR" ]' in pc and '[ "$KREMAIN" -ge 10920 ]' in pc and "KA_OLD_PID=474" in pc, "keepalive v1.3: unique argv0 tag, exactly one tagged process, remaining >= 10920 s; old 474 informational only")
C("CF-043", has(t, "发行版约束（GPT建议130 ③") and has(t, "核验 4b") and "WSLEXE=/mnt/c/Windows/System32/wsl.exe" in pc and "Ubuntu-24" in pc and "docker-desktop" in pc and "WSL_LIST_UNAVAILABLE" in pc and has(a, "不带 `-d bench-pilot-disposable`"), "GPT130-3 / §3.9: distro constraint in taskbook, precheck 核验4b (fail-closed), and authorization draft")
C("CF-044", has(t, "六类运行环境核验（1–6）+ 一类版本绑定核验（0）") and "六类前置核验" not in t and "6 类检查" not in t and "六类核验" not in t, "GPT130 P2: terminology unified (six runtime-environment checks 1-6 + one version-binding check 0)")
C("CF-045", has(t, "SCOPE_STOP_UNCONFIRMED") and has(t, "OBSERVER_SEAL_FAILED") and has(t, "GPT130 v1.3 rev2 复核与三项裁定") and has(t, "GPT129 v1.3 rev1 复核（退回·P0 未闭合）") and has(t, "GPT131 v1.3 rev3 最终审查（NEEDS SMALL REVISION）") and has(t, "GPT132 v1.3 rev4 冻结审查（NEEDS SMALL REVISION）") and has(t, "v1.3 rev5 冻结候选（GPT建议132"), "taskbook documents rev3/rev4/rev5 changes and GPT129/GPT130/GPT131/GPT132 rows")
UT = EV / "_gateB-helper/v13_unit_tests_rev5.out.txt"
ut = UT.read_text(encoding="utf-8", errors="replace") if UT.exists() else ""
ut_sha = dict((n, s) for s, n in re.findall(r"^([0-9a-f]{64})  .*/(g3_driver_v13\.py|g3_build_v13\.sh)$", ut, re.M))
C("UT-001", (NL + ' "TEST1": "PASS') in ut and ut.count('"state": "SAMPLED"') == 2 and '"state": "SAMPLING_FAILED"' in ut and '"state": "SAMPLED_CGROUP_DEGRADED"' in ut and '"E_state_table": "OK"' in ut and "TEST1_RC=0" in ut and ut.count('"sealed": true') == 4, "unit test rev5 (20:31:16, sandbox /tmp): ZombieObserver A/B/C/D states + sealed=True + seal_errors=[] x4, E state table")
C("UT-002", '"status": "PASS"' in ut and '"unexpected_targets": []' in ut and '"deny_not_allowlisted": {' in ut and "TEST2_RC=0" in ut and "missing-log status = INCOMPLETE" in ut, "unit test: proxy-summary snippet vs REAL BUILD proxy.log (17 lines) -> PASS, deny recorded by decision; missing log -> INCOMPLETE")
C("UT-003", ut_sha.get("g3_driver_v13.py") == sha(EV / "scripts/g3_driver_v13.py") and ut_sha.get("g3_build_v13.sh") == sha(EV / "scripts/g3_build_v13.sh"), "unit-test evidence is bound to the exact driver/build scripts in this package (sha in output == current files)", "%s/%s" % (ut_sha.get("g3_driver_v13.py", "?")[:12], ut_sha.get("g3_build_v13.sh", "?")[:12]))
C("UT-004", '"F_summary_write_fail"' in ut and '"OBSERVER_SUMMARY_WRITE_FAILED:' in ut and '"G_thread_alive_after_join"' in ut and '"OBSERVER_THREAD_ALIVE_AFTER_JOIN"' in ut and ut.count('"sealed": false') == 7 and ut.count('"finish_return": false') == 7, "unit test rev5: open failure + summary write failure / thread alive after join -> sealed=False, finish returns False (GPT130-4/5 runtime evidence)")
C("UT-005", '"H_stop_scope_confirmed_nonexistent"' in ut and '"stop_rc": 5' in ut and '"stop_command_failed": true' in ut and "ActiveState=inactive" in ut and "ActiveState=failed" not in ut and '"cgroup_present_after": false' in ut and '"confirmed": true' in ut, "unit test rev3: stop_scope_confirmed on a non-existent unit: stop rc 5 + stderr recorded, show read back (ActiveState=inactive), cgroup absent -> confirmed (GPT130-1/2/3 runtime evidence)")
C("UT-006", all(f in ut for f in ("F2_partial_write", "F3_fsync_fail", "F4_close_fail", "F5_replace_fail", "F6_dir_fsync_fail")) and ut.count('"final_exists": false') == 5 and ut.count('"final_has_sealed_true": false') == 5 and ut.count('"tmp_left": []') == 5 and ut.count("OBSERVER_SUMMARY_WRITE_FAILED") == 6, "GPT131 R4-02 + GPT132 R5-02 runtime evidence: partial write / file fsync / close / replace / DIRECTORY fsync failures -> sealed=False, NO final summary, no sealed=true on disk, temp files cleaned (5 cases)")
C("UT-007", '"F6_dir_fsync_fail"' in ut and "simulated directory fsync failure" in ut and '"sealed": false' in ut[ut.index("F6_dir_fsync_fail"):ut.index("F6_dir_fsync_fail") + 400], "GPT132 R5-02: directory-fsync failure (file fsync OK) is a seal failure -> sealed=False and no final summary left")
# ---- GPT130 environment actions (六-A isolation recovery, 六-B new keepalive) ----
AE = EV / "00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946"
rec_out = rd(EV / "_gateB-helper/driver_isolation_recovery_gpt130.out.txt")
pre_t = rd(AE / "pre.txt"); post_t = rd(AE / "post.txt")
C("AE-001", all(pathlib.Path(AE, f).exists() for f in ("pre.txt", "post.txt", "apply_rc.txt", "verify.txt", "connectivity-post-recovery.txt")) and "RESULT=RECOVERED" in rec_out and "apply_rc=0" in rd(AE / "apply_rc.txt") and "six_items=1" in rd(AE / "verify.txt"), "GPT130 六-A: approved one-time isolation recovery executed once with pre/post evidence; rc=0; six items PASS", "RESULT line: " + ("RECOVERED" if "RESULT=RECOVERED" in rec_out else "?"))
C("AE-002", "all=0" + NL + "default=2" + NL + "eth0=0" in post_t and "all=2" in pre_t and "63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa  /root/g2/g1c_apply_isolation.sh" in post_t and "100:" + chr(9) + "from" + " all fwmark 0x1 lookup 100" in post_t, "recovery: rp_filter all/eth0 2/0 -> 0/0 (pre/post), script SHA bound, rule 100 present after")
C("AE-003", rd(AE / "connectivity-post-recovery.txt").count("TCP_CONNECT_OK") == 4 and "TCP_CONNECT_FAIL" not in rd(AE / "connectivity-post-recovery.txt") and "pid=1442" in rd(AE / "connectivity-post-recovery.txt") and rd(EV / "_gateB-helper/isolation-recovery-preconditions-20270101.txt").count("Stopped") == 2, "recovery: read-only connectivity via policy path to 4 allowlisted hosts OK, proxy 1442 still listening; preconditions file shows Ubuntu/docker-desktop Stopped")
KJ = EV / "00-precheck/gateB-pre-s00/keepalive-v13-20270101T181033"
kj = json.loads(rd(KJ / "keepalive-v13.json") or "{}")
C("KE-001", kj.get("pid") == 4476 and kj.get("starttime_ticks") == 1121920 and kj.get("cmdline") == "g3-r3-keepalive-v13-20270101 21600" and kj.get("tagged_process_count") == 1 and kj.get("duration_s") == 21600 and kj.get("history", {}).get("pid") == 474 and "RESULT=STARTED" in rd(EV / "_gateB-helper/driver_keepalive_v13_start.out.txt") and "ppid=4454" in rd(KJ / "new-keepalive-settled.txt"), "GPT130 六-B: approved one-time 21600 s keepalive started (pid 4476, ticks 1121920, unique argv0, single instance, settled ppid 4454); old 474 kept as history")
probe = rd(EV / "00-precheck/gateB-pre-s00/entitlement-capability-probe-20270101T181129/probe.txt")
C("EE-001", "Docker version 29.10.2" in probe and "--allow-direct-routing" in probe and "--allow-insecure-entitlement" not in probe.split("-- docker buildx build --help")[0] and "Driver:        docker" in probe and "daemon.json" in probe, "entitlement capability probe (read-only): dockerd 29.10.2 has no entitlement flag/config; only the docker driver builder exists; daemon.json absent -> R-D boundary evidence")

# ================= E. build_v13 =================
C("V13-021", has(t, "S1 一旦再次触发 `OP_ZOMBIE_DETECTED`，立即按原规则写 block 文件、停止 S06") and has(t, "| S06 v1.3 再次触发 S1 `OP_ZOMBIE_DETECTED` | `S1_FAILED`，停止本次 S06 |"), "S1 re-trigger -> stop, no bypass")
C("V13-022", 'post_reconcile "BUILD_FAILED rc=$BRC"' in bv and 'post_reconcile "BUILD_OK"' in bv and has(t, "不论构建成功还是失败，都必须完成只读的构建后对账"), "build_v13 read-only reconciliation on failure AND success")
ok23 = all((EV / ("07-supervision/g3-06-build-attempt%d/summary.json" % n)).exists() and (EV / ("03-image/build-attempt%d/buildkit-inspect.txt" % n)).exists() for n in (1, 2, 3))
ok23 = ok23 and all((EV / ("03-image/build-attempt%d/build.log" % n)).exists() for n in (2, 3)) and not (EV / "03-image/build-attempt1/build.log").exists()
C("V13-023", ok23 and has(t, "三轮记录均原样保留；S06 总体状态为 `BLOCKED`；S07–S13 为 `NOT STARTED`"), "attempts 1-3 evidence present (attempt1 no build.log by design) + taskbook D6")
pr = bv[bv.index("post_reconcile(){"):bv.index("# ---- A. precheck first")]
C("CF-014", 'ss -lntup > "$OUT/ss-after.txt"' in pr and 'diff <(sort "$OUT/ss-before.txt") <(sort "$OUT/ss-after.txt") > "$OUT/ss-diff.txt"' in pr, "ss-after + ss-diff inside post_reconcile (failure path too)")
C("CF-015", "log_exists = os.path.isfile" in bv and 'status = "INCOMPLETE"' in bv and "parse_errors > 0" in bv and 'set(h for h in allowed if h not in ALLOW)' in bv, "proxy log missing/empty/unparseable -> INCOMPLETE; allowed_decisions also allowlist-checked")
C("CF-016", '[ "$PS" != "PASS" ]' in bv and "PROXY_SUMMARY_NOT_PASS" in bv and "exit 1" in bv[bv.index('[ "$PS" != "PASS" ]'):], "proxy summary non-PASS -> exit 1 (build success cannot cover it)")
C("CF-017", 'echo "BUILD_OK" >> "$OUT/build-result.txt"' in bv and not any('echo "BUILD_OK" > "$OUT/build-result.txt"' in l for l in bv_nc), "BUILD_OK appended (never overwrites image identity)")
C("CF-018", 'python3 "$EV/scripts/g3_compose_effective.py"' not in bv, "S06 never invokes S07 g3_compose_effective.py")

# ================= F. history / allowlist / coverage / auth =================
C("V13-024", all((EV / d).exists() for d in ("00-precheck/script-hashes.txt", "02-dataprep/checkout/verify-summary.json", "03-image/pull/new-vs-reused.json")) and not any("v13" in l for l in (EV / "00-precheck/script-hashes.txt").read_text(encoding="utf-8").splitlines()) and has(t, "原 v1.2 `00-precheck/script-hashes.txt` 保持原样"), "S00-S05 evidence present; script-hashes.txt untouched")
ALLOW_T = "httpbin.org,download.docker.com,archive.ubuntu.com,security.ubuntu.com,dl-cdn.alpinelinux.org,cdn.alpinelinux.org,pypi.org,files.pythonhosted.org"
C("V13-025", has(t, ALLOW_T) and has(v12, ALLOW_T) and all(h in bv for h in ('"httpbin.org"', '"download.docker.com"', '"archive.ubuntu.com"', '"security.ubuntu.com"', '"dl-cdn.alpinelinux.org"', '"cdn.alpinelinux.org"', '"pypi.org"', '"files.pythonhosted.org"')), "BUILD allowlist 8 hosts identical (taskbook/v1.2/build_v13)")
C("V13-026", has(t, "预算监控必须持续覆盖 S06 全程；任何断采均按原 S-4 规则处理"), "budget coverage clause")
C("V13-028", has(t, "v1.3 本次授权范围仅为一次 S06 重试") and bind["authorization_scope"] == "S06_ONE_ATTEMPT_ONLY" and "重复执行第二次 S06" in a, "authorization scope: one S06 retry only (taskbook/binding/auth)")
C("V13-029", "| S07–S13 | NOT STARTED |" in t and "| S06 v1.3 | NOT AUTHORIZED（不得启动） |" in t and "本次不授权 S07–S13" in a and "S06 v1.3 不得启动" in a, "S07–S13 NOT STARTED / S06 v1.3 NOT AUTHORIZED (taskbook + authorization draft)")
C("V13-030", all(has(t, x) for x in ("GPT建议127", "GPT建议128", "GPT建议129", "GPT建议130", "GPT建议131", "GPT建议132", "v1.2 FINAL", "**GPT127 阻塞裁定（v1.2 Gate B S06）**", "**GPT128 v1.3 S06 修订**", "**GPT129 v1.3 rev1 复核（退回·P0 未闭合）**", "**GPT130 v1.3 rev2 复核与三项裁定**", "**GPT131 v1.3 rev3 最终审查（NEEDS SMALL REVISION）**", "**GPT132 v1.3 rev4 冻结审查（NEEDS SMALL REVISION）**", "v1.3 rev5 冻结候选（GPT建议132")), "version lineage GPT127-132 + v1.2 FINAL + rev5 freeze candidate")
tb_sha, man_sha, bind_sha = sha(TB), sha(SHA_SET), sha(BIND)
need = (man["g3_driver_v13.py"], man["g3_build_v13.sh"], man["g3_s06_precheck_v13.sh"], man_sha)
ok31 = all(x in t for x in need) and bind["new_taskbook_sha256"] == tb_sha
if a: ok31 = ok31 and all(x in a for x in need) and tb_sha in a and bind_sha in a
C("V13-031", ok31, "SHA cross-binding: taskbook/binding/auth carry 3 script SHAs + manifest SHA + taskbook SHA + binding SHA", "auth present" if a else "auth missing")
C("V13-032", "**v1.3 rev5 · 冻结候选 · 未冻结 · 未授权**" in t and "| v1.3 任务书 | rev5 冻结候选，待 GPT 最终冻结审查；未授权 |" in t and "| v1.3 授权 | 尚未取得 |" in t and not re.search(r"v1\.3[^\n]{0,60}FINAL ACCEPTED", t), "v1.3 marked rev5 freeze candidate, NOT FINAL ACCEPTED, NOT authorized")

# ================= G. static syntax validation (safe; no Docker) =================
r1 = subprocess.run(["bash", "-n", "g3_build_v13.sh"], capture_output=True, cwd=str(EV / "scripts"))
C("ST-001", r1.returncode == 0, "bash -n g3_build_v13.sh", r1.stderr.decode("utf-8", "replace")[:120].strip())
r2 = subprocess.run(["bash", "-n", "g3_s06_precheck_v13.sh"], capture_output=True, cwd=str(EV / "scripts"))
C("ST-002", r2.returncode == 0, "bash -n g3_s06_precheck_v13.sh", r2.stderr.decode("utf-8", "replace")[:120].strip())
r3 = subprocess.run([sys.executable, "-m", "py_compile", str(EV / "scripts/g3_driver_v13.py")], capture_output=True)
C("ST-003", r3.returncode == 0, "python -m py_compile g3_driver_v13.py", r3.stderr.decode("utf-8", "replace")[:120])
raws = [(EV / "scripts" / f).read_bytes() for f in ("g3_driver_v13.py", "g3_build_v13.sh", "g3_s06_precheck_v13.sh")]
C("ST-004", all(bytes([0]) not in b and b"\r" not in b for b in raws), "no NUL / no CR bytes in the three scripts (LF only)")
C("ST-005", raws[0].startswith(b"#!/usr/bin/env python3") and raws[1].startswith(b"#!/bin/bash\n") and raws[2].startswith(b"#!/bin/bash\n"), "shebangs intact")

# ================= H. baseline table integrity =================
for i, (u, os_) in enumerate((("g3-00-precheck", 180), ("g3-01-checkout", 300), ("g3-02-datareview", 300), ("g3-03-digest-budget", 180), ("g3-04-engine-start", 120),
                              ("g3-05-pull", 600), ("g3-06-build-v13", 10800), ("g3-07-compose", 180), ("g3-08-container", 360), ("g3-09-stop-cleanup", 240),
                              ("g3-10-fault-injection", 240), ("g3-11-network-restore", 180), ("g3-12-engine-stop", 120), ("g3-13-seal", 300)), 1):
    C("BASE-%02d" % i, ("| %s | %d |" % (u, os_)) in t, "§7.2 row present: %s OS=%d" % (u, os_))
C("BASE-15", "| g3-06-build | 900 |" not in t and "timeout 840s docker buildx build" not in t, "no stale S06 row / timeout 840s")
C("BASE-16", "### 3.9 v1.3 S06 局部修订与 S00–S05 证据继续有效性" in t and "### S1 OP_ZOMBIE_DETECTED 调查规则（GPT建议128）" in t and "- **D6（r3 S06 三轮失败 → v1.3 局部修订，GPT建议127/128）**" in t, "§3.9 / S1 rules / D6 present")
C("BASE-17", "v1.3 续执行授权（GPT建议127/128）" in t and "### 5.2 受控拉取与构建（含 F-3 裁定）" in t and "### 5.3 容器资源约束" in t, "§10.2 v1.3 auth rule; §5.2/§5.3 intact")
C("BASE-18", hashlib.sha256(TB.read_bytes()).hexdigest() == tb_sha, "taskbook sha stable during check")

# ---- GPT建议131 (rev4): R4-01 gpt_rulings semantics, R4-02 atomic sealing, R4-03 one-time authorization consumed ----
gr = bind.get("gpt_rulings")
C("R4-01", isinstance(gr, list) and len(gr) == 6 and all(isinstance(x, str) and len(x) >= 20 for x in gr) and len(set(gr)) == 6 and [re.match(r"^GPT建议(1\d\d) \(", x).group(1) for x in gr if re.match(r"^GPT建议(1\d\d) \(", x)] == ["127", "128", "129", "130", "131", "132"] and all(re.match(r"^GPT建议1\d\d \(.+\)$", x) for x in gr), "GPT131 R4-01: binding gpt_rulings = 6 complete unique strings (127-132, in order, each 'GPT建议NNN (...)'); no single-character fragments, no duplicates")
C("R4-02", "def _write_json_atomic(" in dv and "_write_json_atomic(self.summary_path, summary)" in dv and "os.replace(tmp, path)" in dv and "os.fsync(f.fileno())" in dv and "f.flush()" in dv and "f.close(); f = None" in dv and "os.unlink(tmp)" in dv and 'with open(self.summary_path, "w"' not in dv and "self.sealed = not self.seal_errors" in dv and "return self.sealed" in dv, "GPT131 R4-02: observer summary committed atomically (temp file + json.dump + flush + fsync + close + os.replace + dir fsync); temp removed on any failure; sealed set only after commit; no direct write to the final path")
C("R4-03", has(t, "隔离恢复授权均为一次性、独立授权、执行后即消耗") and has(t, "不得引用任何已使用完毕的授权（六-A / 事件 C）或一般性的发行版启动要求（§2.2）作为授权依据") and has(t, "保持 `BLOCKED_ENV`，不得继续构建") and "隔离状态发生变化时，必须重新执行授权范围内的隔离恢复与复验" not in t and has(a, "引用已经使用完毕的隔离恢复授权（六-A：GPT建议130") and bind.get("isolation_recovery_record", {}).get("consumed") is True and bind.get("isolation_recovery_record", {}).get("reuse_forbidden") is True, "GPT131 R4-03 + GPT132 R5-01: §3.9 + auth draft + binding state the 六-A and event C authorizations are consumed; isolation change -> stay BLOCKED_ENV, no auto re-apply; §2.2 distro-start requirement is not an authorization")

# ---- GPT建议132 (rev5): R5-01 isolation-recovery authorization semantics, R5-02 dir fsync necessary condition, event C record ----
C("R5-01", has(t, "首先只读核验") and has(t, "执行隔离恢复脚本 `bash /root/g2/g1c_apply_isolation.sh` 必须有独立、有效且尚未消耗的授权") and has(t, "不得将历史授权、已消耗授权或一般性的发行版启动要求（本条）解释为隔离恢复授权") and "→ `bash /root/g2/g1c_apply_isolation.sh` → 复验（rule 100" not in t and has(t, "立即按 §2.2 ① **只读**核脚本 SHA 与六项隔离状态") and has(t, "本条为历史 Gate 0 步骤描述，不构成恢复授权") and has(t, "历史 S00 脚本行为描述，不得作为任何隔离恢复授权的依据") and has(a, "或把 §2.2 的发行版启动要求当作隔离恢复授权"), "GPT132 R5-01: §2.2 / §3.8 Gate 0 ②→③ / §7.2 S00 / auth draft unified — distro start = read-only check only (all pass -> continue, any mismatch -> BLOCKED_ENV); running the recovery script needs an independent, valid, unconsumed authorization; old automatic-apply wording gone")
C("R5-02", "NECESSARY condition of a successful seal" in dv and "replaced = True" in dv and "if replaced:" in dv and "os.unlink(path)" in dv and ("        dfd = os.open(d, os.O_RDONLY)\n        try:\n            os.fsync(dfd)\n        finally:\n            os.close(dfd)") in dv and "fsync(dir, best effort)" not in dv and "except Exception:\n            pass\n    except BaseException:" not in dv, "GPT132 R5-02: directory fsync is a necessary condition (no try/except-pass); failure -> temp removed + final removed again (replaced flag) + raise -> seal_errors, never sealed=True")
ECJ = EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051/isolation-recovery-event-C.json"
ecj = json.loads(ECJ.read_text(encoding="utf-8")) if ECJ.exists() else {}
C("EC-001", ecj.get("event") == "isolation-recovery-event-C" and "GPT建议132" in ecj.get("authority", "") and ecj.get("apply_rc") == 0 and ecj.get("six_items_pass") is True and ecj.get("connectivity_ok") is True and ecj.get("consumed") is True and ecj.get("script_sha256") == "63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa", "GPT132 §二: event C isolation recovery executed once under independent one-time authorization (record: event/isolation-recovery-event-C, rc=0, six items PASS, connectivity OK, consumed)")
ECE = EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051"
C("EC-002", ("-- rp_filter all/default/eth0/docker0 --" + NL + "all=2" + NL + "default=2" + NL + "eth0=0") in rd(ECE / "pre.txt") and ("-- rp_filter all/default/eth0/docker0 --" + NL + "all=0" + NL + "default=2" + NL + "eth0=0") in rd(ECE / "post.txt") and "six_items=1" in rd(ECE / "verify.txt") and "apply_rc=0" in rd(ECE / "apply_rc.txt") and rd(ECE / "connectivity-post-recovery.txt").count("TCP_CONNECT_OK") == 4 and "TCP_CONNECT_FAIL" not in rd(ECE / "connectivity-post-recovery.txt") and "pid=1442" in rd(ECE / "connectivity-post-recovery.txt") and "nstat_before: ['TcpExtIPReversePathFilter       28" in rd(ECE / "connectivity-post-recovery.txt") and "nstat_after: ['TcpExtIPReversePathFilter       28" in rd(ECE / "connectivity-post-recovery.txt"), "event C evidence: rp_filter all/eth0 2/0 -> 0/0; six items PASS; rc 0; SO_MARK 0x1 connectivity 4/4 OK; proxy 1442 still listening 127.0.0.1:18080; TcpExtIPReversePathFilter 28 -> 28")
C("EC-003", bind.get("isolation_recovery_eventC_record", {}).get("consumed") is True and bind.get("isolation_recovery_eventC_record", {}).get("reuse_forbidden") is True and (EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T202933").is_dir() and (EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203031").is_dir() and not (EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T202933/apply_rc.txt").exists() and not (EV / "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203031/apply_rc.txt").exists() and "all=0" + NL + "default=2" + NL + "eth0=0" in rd(EV / "00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946/post.txt"), "event C record in binding (consumed, reuse forbidden); two precondition-aborted attempts kept without apply_rc (script never executed); 六-A evidence untouched")

# ================= write =================
hdr = ["# G3 v1.3 rev5 冻结候选机械一致性检查 · 2027-01-01",
       "file: %s" % TB.name, "bytes: %d" % TB.stat().st_size, "sha256: %s" % tb_sha,
       "scripts: g3_driver_v13.py %s | g3_build_v13.sh %s | g3_s06_precheck_v13.sh %s | v13-script-sha256.txt %s | v13-version-binding.json %s" % (man["g3_driver_v13.py"], man["g3_build_v13.sh"], man["g3_s06_precheck_v13.sh"], man_sha, bind_sha),
       "ids unique: %d checks, %d distinct ids" % (len(rows), len(ids)), "",
       "| 结果 | 编号 | 检查项 | 备注 |", "|---|---|---|---|"]
esc = lambda s: str(s).replace("|", "\\|")
body = ["| %s | %s | %s | %s |" % (r[0], r[1], esc(r[2]), esc(r[3])) for r in rows]
npass = sum(1 for r in rows if r[0] == "PASS"); nfail = len(rows) - npass
tail = ["", "本检查仅验证文件存在性、SHA-256、文本字段、版本引用、命令参数、脚本静态语法（bash -n / py_compile）和跨文件一致性，不替代脚本运行测试、S1/S2 监督验证或真实 Docker 构建验证。", "",
        "TOTAL=%d PASS=%d FAIL=%d" % (len(rows), npass, nfail)]
OUT.write_text("\n".join(hdr + body + tail) + "\n", encoding="utf-8")
print("\n".join(hdr[-4:] + ["..."] + [r for r in body if r.startswith("| FAIL")] + tail))
