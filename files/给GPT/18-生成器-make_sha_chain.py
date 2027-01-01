# -*- coding: utf-8 -*-
"""make_sha_chain.py — regenerate the v1.3 DRAFT SHA binding chain in GPT128 §6.2 order:
scripts -> v13-script-sha256.txt -> taskbook (patch_v13.py, embeds script + manifest SHAs) -> v13-version-binding.json
-> authorization draft (embeds taskbook/scripts/manifest/binding SHAs). Draft only: never freezes, never authorizes."""
import hashlib, json, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:/desk-top/NVIDIA DGX Spark黑客松")
ARENA = ROOT / "假期计划/阿里云Agent攻防挑战赛"
EV = ROOT / "ic27-tmp/g3-r3-20270101"
HERE = pathlib.Path(__file__).parent
TB = ARENA / "外部Docker试跑-阶段B-G3-第2题FlagCommand单题任务书-v1.3-草案-20270101.md"
AUTH = ARENA / "G3-r3-S06续执行授权文本-草案-20270101.md"
SHA_SET = EV / "00-precheck/v13-script-sha256.txt"
BIND = EV / "00-precheck/v13-version-binding.json"
RULE = EV / "00-precheck/v13-entitlement-evidence-rule.json"
SCRIPTS = ["g3_driver_v13.py", "g3_build_v13.sh", "g3_s06_precheck_v13.sh"]

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

# 1. manifest (relative to EV; LF only)
man = "".join("%s  scripts/%s\n" % (sha(EV / "scripts" / f), f) for f in SCRIPTS)
SHA_SET.write_bytes(man.encode("utf-8"))
print("manifest", sha(SHA_SET))

# 2. taskbook
old_tb = sha(TB) if TB.exists() else None
r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "patch_v13.py")], capture_output=True, cwd=str(HERE))
print(r.stdout.decode("utf-8", "replace").strip()[-300:])
assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
new_tb = sha(TB)

# 3. binding
bind = json.loads(BIND.read_text(encoding="utf-8"))
for f in SCRIPTS:
    bind["scripts"][f]["sha256"] = sha(EV / "scripts" / f)
bind["script_manifest"]["sha256"] = sha(SHA_SET)
bind["entitlement_evidence_rule"]["sha256"] = sha(RULE)
bind["new_taskbook_sha256"] = new_tb
# keepalive v1.3 identity: data-driven from the approved startup record (GPT建议130 ②), never hand-copied
KA_REL = "00-precheck/gateB-pre-s00/keepalive-v13-20270101T181033/keepalive-v13.json"
ka = json.loads((EV / KA_REL).read_text(encoding="utf-8"))
bind["keepalive_identity_record"] = {
    "tag": ka["tag"], "pid": ka["pid"], "cmdline": ka["cmdline"], "starttime_ticks_field22": ka["starttime_ticks"],
    "ppid_at_record": ka["ppid"], "ppid_settled_expected": 4454,
    "ppid_note": "settled PPID 4454 = /init of the launching wsl.exe session (recorded read-only 18:10:44); 1 accepted if reparented after that /init exits",
    "start_wall_clock": ka["start_wall"], "expires": ka["expires_wall"], "duration_s": ka["duration_s"],
    "min_remaining_s": 10920, "authority": ka["authority"], "record_file": KA_REL,
    "single_instance": True, "no_renew_no_restart_no_second_instance": True, "history": ka["history"]}
# event C isolation recovery (GPT建议132 §二, independent one-time authorization; executed once 2027-01-01 20:30:51, consumed)
EC_REL = "00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051/isolation-recovery-event-C.json"
ec = json.loads((EV / EC_REL).read_text(encoding="utf-8"))
bind["isolation_recovery_eventC_record"] = {"event": ec["event"], "authority": ec["authority"], "executed_at": ec["executed_at"], "script_sha256": ec["script_sha256"], "apply_rc": ec["apply_rc"], "six_items_pass": ec["six_items_pass"], "connectivity_ok": ec["connectivity_ok"], "nstat_before": ec["nstat_TcpExtIPReversePathFilter_before"], "nstat_after": ec["nstat_TcpExtIPReversePathFilter_after"], "rp_filter_before": "all=2 eth0=0", "rp_filter_after": "all=0 eth0=0", "consumed": True, "reuse_forbidden": True, "aborted_precondition_attempts": ["isolation-recovery-eventC-20270101T202933", "isolation-recovery-eventC-20270101T203031"], "note": "aborted before any action (no script executed); evidence dirs kept as history; 六-A evidence untouched", "record_file": EC_REL}
bind["entitlement_evidence_rule"]["status"] = "GPT130_R_D_BLOCKED_ENV"
bind["revision"] = "rev5 small revision (GPT建议132: R5-01 §2.2/§3.8/§3.9 isolation-recovery authorization semantics unified / R5-02 directory fsync = necessary condition of atomic sealing + F6 test / event C isolation recovery executed once under independent one-time authorization / SHA chain + auth draft + mech report regenerated)"
bind["isolation_recovery_record"] = {"authority": "GPT建议130 六-A (approved once, CONSUMED 2027-01-01 18:09:46; re-running requires new separate authorization - GPT建议131 R4-03)", "executed": "2027-01-01T18:09:46+08:00", "script": "/root/g2/g1c_apply_isolation.sh",
                                     "script_sha256": "63eac81fe33e59e48a44d4b6318081b828aecccf04263e533b94f7bd99e9dcaa", "apply_rc": 0, "six_items": "PASS",
                                     "rp_filter_all_eth0": "0/0", "consumed": True, "reuse_forbidden": True,
                                     "evidence_dir": "00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946/"}
# R4-01 (GPT建议131): gpt_rulings is REBUILT deterministically on every run (complete strings, no fragments, no duplicates).
# (rev3 damage: a string was += onto the list once -> single-character entries; and the dedupe key missed the space after "129".)
bind["gpt_rulings"] = [
    "GPT建议127 (S06 blocked ruling; direction A)",
    "GPT建议128 (v1.3 S06 revision spec)",
    "GPT建议129 (rev2 targeted fix: P0-1/P0-2/P0-3 + P1-1..P1-8; draft resubmitted, not frozen)",
    "GPT建议130 (rev3: entitlement R-A rejected / R-D adopted = BLOCKED_ENV in current env; new keepalive 21600 s approved once; isolation recovery approved once; driver scope-stop confirmation; S06 build NOT approved; submit rev3 freeze candidate)",
    "GPT建议131 (rev3 final review NEEDS SMALL REVISION: R4-01 gpt_rulings array + semantic checks; R4-02 atomic observer summary sealing; R4-03 §3.9 one-time isolation authorization consumed; R4-04 regenerate SHA chain/auth draft/mech report; docker-container builder creation NOT approved; keepalive 4476 no renewal, natural expiry)",
    "GPT建议132 (rev4 review NEEDS SMALL REVISION: R5-01 unify §2.2/§3.8/§3.9 isolation-recovery authorization semantics; R5-02 directory fsync failure semantics + test; event C isolation recovery approved once as independent one-time authorization and executed; entitlement R-D, no builder, keepalive no renewal, S06 NOT AUTHORIZED; submit new freeze candidate after rev5)",
]
raw = BIND.read_text(encoding="utf-8")
indent = 1 if raw.startswith('{\n "') else 2
BIND.write_bytes((json.dumps(bind, ensure_ascii=False, indent=indent) + "\n").encode("utf-8"))
new_bind = sha(BIND)
print("binding", new_bind, "indent", indent)

# 4. authorization draft: rewrite each binding-table row by its label (order-independent; exactly one row per label)
a = AUTH.read_text(encoding="utf-8")
a2 = a
rows = {
    "v1.3 任务书 SHA-256": new_tb,
    "`g3_driver_v13.py` SHA-256": bind["scripts"]["g3_driver_v13.py"]["sha256"],
    "`g3_build_v13.sh` SHA-256": bind["scripts"]["g3_build_v13.sh"]["sha256"],
    "`g3_s06_precheck_v13.sh` SHA-256": bind["scripts"]["g3_s06_precheck_v13.sh"]["sha256"],
    "`v13-script-sha256.txt` SHA-256": bind["script_manifest"]["sha256"],
    "`v13-version-binding.json` SHA-256": new_bind,
    "`v13-entitlement-evidence-rule.json` SHA-256": bind["entitlement_evidence_rule"]["sha256"],
}
for label, val in rows.items():
    pat = re.compile(r"(\| " + re.escape(label) + r" \| `)[0-9a-f]{64}(`)")
    n = len(pat.findall(a2))
    if n == 0 and label.startswith("`v13-entitlement"):
        continue  # row not present in this draft; binding still carries it
    assert n == 1, (label, n)
    a2 = pat.sub(lambda m: m.group(1) + val + m.group(2), a2)
if a2 != a:
    AUTH.write_bytes(a2.encode("utf-8"))
print("auth", sha(AUTH), "changed", a2 != a)
print("TASKBOOK", new_tb, TB.stat().st_size)
for f in SCRIPTS: print(f, bind["scripts"][f]["sha256"])
print("SUMMARY", json.dumps({"taskbook": new_tb, "manifest": sha(SHA_SET), "binding": new_bind, "auth": sha(AUTH)}))
