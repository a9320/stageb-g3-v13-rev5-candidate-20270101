#!/bin/bash
# READ-ONLY unit tests for g3_driver_v13.ZombieObserver and the g3_build_v13 proxy-summary snippet.
# Sandbox only (/tmp); NO systemd-run scope, NO watchdog/S1/S2, NO docker build, NO writes to EV. NOT S06.
SC="/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101/scripts"
SB="/tmp/v13-unit-$(date +%Y%m%dT%H%M%S)"; mkdir -p "$SB"
echo "sandbox=$SB"; date -Iseconds
echo "-- syntax --"; bash -n "$SC/g3_build_v13.sh" && echo "bash -n build_v13 OK"; bash -n "$SC/g3_s06_precheck_v13.sh" && echo "bash -n precheck OK"
python3 -m py_compile "$SC/g3_driver_v13.py" && echo "py_compile driver OK"
echo "-- sha of scripts under test --"; sha256sum "$SC/g3_driver_v13.py" "$SC/g3_build_v13.sh"
echo
echo "=== TEST 1 (rev3): ZombieObserver + stop_scope_confirmed (import module; main() NOT called) ==="
python3 - "$SC" "$SB" <<'PY'
import importlib.util, json, os, sys, threading, time
sc, sb = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("g3_driver_v13", os.path.join(sc, "g3_driver_v13.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
assert not hasattr(m, "_SIDE_EFFECT"), "unexpected"
Z = m.ZombieObserver
GOOD = "/sys/fs/cgroup/init.scope/cgroup.procs"       # PID 1 only: tiny, stable, read-only
BAD = "/sys/fs/cgroup/system.slice/does-not-exist.scope/cgroup.procs"
assert os.path.isfile(GOOD), GOOD
results = {}
def run_case(name, cg, plan):
    d = os.path.join(sb, name); os.makedirs(d)
    o = Z("unit-test", d); o.cg = cg; o.start(); plan(o); o.finish()
    s = json.load(open(o.summary_path))
    results[name] = {"state": s["sampling_state"], "samples": s["samples"], "unreadable": s["cgroup_unreadable_samples"],
                     "midrun": s["cgroup_unreadable_midrun"], "trailing": s["cgroup_unreadable_trailing"], "sealed": s["sealed"],
                     "seal_errors": s.get("seal_errors"),
                     "pids_seen": s["pids_seen"], "errors": s["observer_errors"], "alive": o.is_alive()}
    return o
run_case("A_missing_cgroup", BAD, lambda o: time.sleep(0.3))
run_case("B_stable_cgroup", GOOD, lambda o: time.sleep(0.5))
def midrun(o):
    time.sleep(0.25); o.cg = BAD; time.sleep(0.25); o.cg = GOOD; time.sleep(0.25)
run_case("C_midrun_gap", GOOD, midrun)
def trailing(o):
    time.sleep(0.3); o.cg = BAD; time.sleep(0.25)
run_case("D_trailing_gap", GOOD, trailing)
# pure-function checks
o = Z("x", sb); assert o.state() == "NO_SAMPLES"; o.cg_unreadable = 3; assert o.state() == "SAMPLING_FAILED"
o = Z("x", sb); o.samples = 5; o.cg_unreadable_midrun = 2; assert o.state() == "SAMPLED_CGROUP_DEGRADED"
o = Z("x", sb); o.samples = 5; o.cg_unreadable_streak = 7; assert o.state() == "SAMPLED"
o.errors = 1; assert o.state() == "SAMPLING_FAILED"; results["E_state_table"] = "OK"
exp = {"A_missing_cgroup": "SAMPLING_FAILED", "B_stable_cgroup": "SAMPLED", "C_midrun_gap": "SAMPLED_CGROUP_DEGRADED", "D_trailing_gap": "SAMPLED"}
# GPT130: sealing anomalies must never be reported as sealed=True
d = os.path.join(sb, "F_summary_write_fail"); os.makedirs(d); o = Z("u", d); o.cg = GOOD; o.start(); time.sleep(0.2)
o.summary_path = os.path.join(sb, "no-such-dir", "s.json"); ret = o.finish()
results["F_summary_write_fail"] = {"finish_return": ret, "sealed": o.sealed, "seal_errors": o.seal_errors, "finish_attempted": o.finish_attempted, "alive": o.is_alive()}
d = os.path.join(sb, "G_thread_alive_after_join"); os.makedirs(d); o = Z("u", d); o.cg = GOOD; o.start(); time.sleep(0.2); o.is_alive = (lambda: True); ret = o.finish()
results["G_thread_alive_after_join"] = {"finish_return": ret, "sealed": o.sealed, "seal_errors": o.seal_errors}
# GPT建议131 R4-02: atomic sealing — partial write / fsync / close / replace failures must leave NO sealed summary
import builtins
real_dump, real_fsync, real_replace, real_open = m.json.dump, m.os.fsync, m.os.replace, builtins.open
def _mk(name):
    dd = os.path.join(sb, name); os.makedirs(dd); oo = Z("u", dd); oo.cg = GOOD; oo.start(); time.sleep(0.2); return dd, oo
def _res(dd, oo, ret):
    fp = oo.summary_path
    txt = open(fp, encoding="utf-8").read() if os.path.exists(fp) else None
    return {"finish_return": ret, "sealed": oo.sealed, "seal_errors": oo.seal_errors, "final_exists": os.path.exists(fp),
            "final_has_sealed_true": bool(txt and '"sealed": true' in txt), "tmp_left": [x for x in os.listdir(dd) if ".tmp." in x]}
def bad_dump(obj, f, **kw):
    f.write('{"partial": '); raise ValueError("simulated partial write")
dd, oo = _mk("F2_partial_write"); m.json.dump = bad_dump
try: ret = oo.finish()
finally: m.json.dump = real_dump
results["F2_partial_write"] = _res(dd, oo, ret)
def bad_fsync(fd): raise OSError("simulated fsync failure")
dd, oo = _mk("F3_fsync_fail"); m.os.fsync = bad_fsync
try: ret = oo.finish()
finally: m.os.fsync = real_fsync
results["F3_fsync_fail"] = _res(dd, oo, ret)
class CloseFail:
    def __init__(self, f): self._f = f
    def write(self, *a): return self._f.write(*a)
    def flush(self): return self._f.flush()
    def fileno(self): return self._f.fileno()
    def close(self): self._f.close(); raise OSError("simulated close failure")
def fake_open(path, *a, **k):
    if ".tmp." in str(path): return CloseFail(real_open(path, *a, **k))
    return real_open(path, *a, **k)
dd, oo = _mk("F4_close_fail"); m.open = fake_open
try: ret = oo.finish()
finally: del m.open
results["F4_close_fail"] = _res(dd, oo, ret)
def bad_replace(a, b): raise OSError("simulated replace failure")
dd, oo = _mk("F5_replace_fail"); m.os.replace = bad_replace
try: ret = oo.finish()
finally: m.os.replace = real_replace
results["F5_replace_fail"] = _res(dd, oo, ret)
# GPT建议132 R5-02: directory fsync failure (file fsync OK) must fail the seal and leave NO final summary
import stat as _stat
def bad_dir_fsync(fd):
    if _stat.S_ISDIR(os.fstat(fd).st_mode): raise OSError("simulated directory fsync failure")
    return real_fsync(fd)
dd, oo = _mk("F6_dir_fsync_fail"); m.os.fsync = bad_dir_fsync
try: ret = oo.finish()
finally: m.os.fsync = real_fsync
results["F6_dir_fsync_fail"] = _res(dd, oo, ret)
for k in ("F2_partial_write", "F3_fsync_fail", "F4_close_fail", "F5_replace_fail", "F6_dir_fsync_fail"):
    r = results[k]
    assert r["sealed"] is False and r["finish_return"] is False and r["final_exists"] is False and r["final_has_sealed_true"] is False and r["tmp_left"] == [] and any(e.startswith("OBSERVER_SUMMARY_WRITE_FAILED") for e in r["seal_errors"]), (k, r)
# H: stop_scope_confirmed on a clearly non-existent unit (systemctl stop of an unknown unit is a no-op)
h = m.stop_scope_confirmed("g3-zz-nonexistent-unit-zcode-test"); results["H_stop_scope_confirmed_nonexistent"] = h
assert h["confirmed"] is True and h["cgroup_present_after"] is False and "ActiveState=inactive" in (h["active_state_after"] or ""), h
assert results["F_summary_write_fail"]["sealed"] is False and any(e.startswith("OBSERVER_SUMMARY_WRITE_FAILED") for e in results["F_summary_write_fail"]["seal_errors"])
assert results["G_thread_alive_after_join"]["sealed"] is False and "OBSERVER_THREAD_ALIVE_AFTER_JOIN" in results["G_thread_alive_after_join"]["seal_errors"]
assert all(results[k]["sealed"] is True for k in exp) and all(results[k]["seal_errors"] == [] for k in exp)
exp = {"A_missing_cgroup": "SAMPLING_FAILED", "B_stable_cgroup": "SAMPLED", "C_midrun_gap": "SAMPLED_CGROUP_DEGRADED", "D_trailing_gap": "SAMPLED"}
ok = all(results[k]["state"] == v for k, v in exp.items()) and not any(results[k]["alive"] for k in exp) and all(results[k]["sealed"] for k in exp)
assert results["C_midrun_gap"]["midrun"] > 0 and results["D_trailing_gap"]["midrun"] == 0 and results["D_trailing_gap"]["trailing"] > 0 and results["B_stable_cgroup"]["midrun"] == 0
# jsonl content for B
jl = [json.loads(l) for l in open(os.path.join(sb, "B_stable_cgroup", "zombie-observer.jsonl"), encoding="utf-8")]
evs = [j["event"] for j in jl]; results["B_jsonl_events"] = {e: evs.count(e) for e in set(evs)}
results["B_first_seen_pid1"] = any(j.get("pid") == 1 and j.get("comm") for j in jl if j["event"] == "PID_FIRST_SEEN")
ok = ok and "PID_FIRST_SEEN" in evs and "CGROUP_UNREADABLE" not in evs
results["TEST1"] = "PASS" if ok else "FAIL"
print(json.dumps(results, ensure_ascii=False, indent=1))
PY
echo "TEST1_RC=$?"
echo
echo "=== TEST 2: build_v13 proxy-summary snippet vs REAL BUILD proxy.log (read-only; output -> sandbox) ==="
python3 - "$SC/g3_build_v13.sh" "/mnt/d/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101/01-network/allowlist-build/proxy.log" "$SB/proxy-summary-real.json" <<'PY'
import re, subprocess, sys, json, os
src, log, out = sys.argv[1:4]
m = re.search(r"python3 - \"\$EV/01-network/allowlist-build/proxy.log\" \"\$OUT/proxy-summary.json\" <<'PY'\n(.*?)\nPY\n", open(src, encoding="utf-8").read(), re.S)
assert m, "snippet not found"
code = m.group(1)
open(os.path.join(os.path.dirname(out), "snippet.py"), "w", encoding="utf-8").write(code)
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(out), "snippet.py"), log, out], capture_output=True, text=True)
print("snippet rc", r.returncode, r.stdout.strip()[:300], r.stderr.strip()[:300])
print(json.dumps(json.load(open(out, encoding="utf-8")), ensure_ascii=False, indent=1))
PY
echo "TEST2_RC=$?"
echo "=== TEST 3: same snippet with missing log -> must be INCOMPLETE, never PASS ==="
python3 "$SB/snippet.py" "$SB/no-such-proxy.log" "$SB/proxy-summary-missing.json"; python3 -c "import json,sys;print('missing-log status =', json.load(open(sys.argv[1]))['status'])" "$SB/proxy-summary-missing.json"
echo "SANDBOX=$SB"
