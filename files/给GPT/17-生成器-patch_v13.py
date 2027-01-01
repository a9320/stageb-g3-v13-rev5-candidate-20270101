# -*- coding: utf-8 -*-
"""patch_v13.py — from G3 taskbook v1.2 FINAL (read-only) to v1.3 DRAFT per GPT建议128 §一 (S06 local revision)."""
import pathlib, hashlib, sys, re
sys.stdout.reconfigure(encoding="utf-8")

base = pathlib.Path(r"D:/desk-top/NVIDIA DGX Spark黑客松/假期计划/阿里云Agent攻防挑战赛")
EV = pathlib.Path(r"D:/desk-top/NVIDIA DGX Spark黑客松/ic27-tmp/g3-r3-20270101")
src = base / "外部Docker试跑-阶段B-G3-第2题FlagCommand单题任务书-v1.2-FINAL-20270101.md"
dst = base / "外部Docker试跑-阶段B-G3-第2题FlagCommand单题任务书-v1.3-草案-20270101.md"
t = src.read_text(encoding="utf-8")
assert hashlib.sha256(src.read_bytes()).hexdigest() == "a7afa91f719c5b84c8ddf1ca1a58ed8c447dcd77fef3d2cb7187e0f35579d4dc"

SH = {}
for k, f in (("driver", "g3_driver_v13.py"), ("build", "g3_build_v13.sh"), ("precheck", "g3_s06_precheck_v13.sh")):
    SH[k] = hashlib.sha256((EV / "scripts" / f).read_bytes()).hexdigest()
SH["manifest"] = hashlib.sha256((EV / "00-precheck/v13-script-sha256.txt").read_bytes()).hexdigest()
print("SHA driver", SH["driver"]); print("SHA build", SH["build"]); print("SHA precheck", SH["precheck"]); print("SHA manifest", SH["manifest"])


def rep(s, old, new, expect=1):
    n = s.count(old)
    assert n == expect, ("count=%d (exp %d): %r" % (n, expect, old[:140]))
    return s.replace(old, new)


# ---- (1) header: title / status / basis line ----
t = rep(t,
        "# 外部 Docker 试跑 · 阶段 B · G3 第 2 题 Flag Command 单题任务书（**v1.2 FINAL · 已冻结**；不构成执行授权）· 2027-01-01",
        "# 外部 Docker 试跑 · 阶段 B · G3 第 2 题 Flag Command 单题任务书（**v1.3 rev5 · 冻结候选 · 未冻结 · 未授权**；不构成执行授权；基于 v1.2 FINAL 按 GPT建议127/128 修订、GPT建议129 P0/P1 修订、GPT建议130 裁定落实、GPT建议131 R4-01~R4-04 小修、GPT建议132 R5-01~R5-02 小修：仅 S06 局部）· 2027-01-01")
t = rep(t,
        "> 状态：**v1.2 FINAL · 已冻结（GPT建议123 = TASKBOOK FINAL ACCEPTED；仅文档；不构成执行授权；FINAL ACCEPTED ≠ Gate 0/A/B 授权）**。",
        "> 状态：**v1.3 rev5 · 冻结候选（仅文档；不构成执行授权；基于 v1.2 FINAL（GPT建议123）按 GPT建议127/128 作 S06 局部修订，按 GPT建议129 完成 P0/P1 修订，按 GPT建议130 落实 R-D/新 keepalive/隔离恢复/scope 停止确认/§3.9 发行版约束，按 GPT建议131 完成 R4-01~R4-04 小修，并按 GPT建议132 完成 R5-01~R5-02 小修：§2.2/§3.8/§3.9 隔离恢复授权语义统一（只读核验；恢复须独立未消耗授权）、目录 fsync 为封存必要条件并补测试、事件 C 隔离恢复（独立一次性授权）已执行并记录；待 GPT 最终冻结审查 → 用户重新授权；v1.3 不继承 v1.2 Gate B 授权；S06 v1.3 未授权、不得启动）**。")
t = rep(t,
        "ZCode 预算监控断采请示（GPT建议121 裁定，2027-01-01）。\n> 冻结许可：",
        "ZCode 预算监控断采请示（GPT建议121 裁定，2027-01-01）；ZCode S06 阻塞报告与请求包（GPT建议127 裁定，2027-01-01）；ZCode v1.3 出稿请求包（GPT建议128 修订稿，2027-01-01）；ZCode v1.3 草案包（GPT建议129 退回·P0/P1 修订要求，2027-01-01）。\n> 冻结许可：")
# append v1.3 changelog after the v1.2 FINAL sentence in the long changelog line
t = rep(t,
        "FINAL ACCEPTED 不等于 Gate 0 授权（Gate 0/A/B 各自单独授权）。\n> 任务编号：",
        "FINAL ACCEPTED 不等于 Gate 0 授权（Gate 0/A/B 各自单独授权）。**v1.3 草案（GPT建议127 阻塞裁定 + GPT建议128 修订稿，2027-01-01）**：run `g3-r3-20270101` 的 v1.2 Gate B 执行中 S00–S05 按提交证据记录为 PASS，S06 三轮尝试全部失败（attempt1 S1 `STOPPED:OP_ZOMBIE_DETECTED`；attempt2/3 `timeout 840s` rc=124）→ S06 BLOCKED、S07–S13 NOT STARTED → **方向 A：仅修订 S06**（OS `RuntimeMaxSec=10800`、构建命令 `timeout --signal=TERM --kill-after=45s 10740s`；新增版本化脚本 `g3_driver_v13.py` / `g3_build_v13.sh` / `g3_s06_precheck_v13.sh`，原脚本 SHA 不变；scope 外只读 zombie observer；S1 原判定不变；新增 §3.9 S00–S05 证据继续有效性条款；§2.10 新增 D6）。v1.3 不继承 v1.2 Gate B 授权，仅授权一次 S06 重试；S06 PASS 后 S07–S13 另行授权。**v1.3 rev5 冻结候选（GPT建议132，2027-01-01）**：R5-01 统一 §2.2、§3.8、§3.9 隔离恢复授权语义——§2.2 每次发行版启动后「先只读核验脚本 SHA 与六项隔离状态：全符继续、任一不符 `BLOCKED_ENV`」，执行 `bash /root/g2/g1c_apply_isolation.sh` 须有独立、有效、未消耗的授权，不得将历史授权/已消耗授权/发行版启动要求解释为恢复授权；§3.8 Gate 0 ②→③ 同步（只读检查；恢复需授权）；§3.9 明确六-A 与事件 C 授权均已消耗、§2.2 不构成自动恢复授权；§7.2 S00 描述加注不构成授权依据；R5-02 目录 fsync 为封存成功的必要条件（非 best-effort）：失败 → 删除临时文件与本次已替换出的最终 summary、记 `seal_errors`、不得 sealed=True；单元测试补 F6 目录 fsync 失败；事件 C 隔离恢复（GPT建议132 §二 独立一次性授权）2027-01-01 20:30:51 执行 rc=0、六项复验 PASS、rp_filter all/eth0=0/0、allowlist 连通性复核 PASS、`TcpExtIPReversePathFilter` 28→28；证据 `00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051/`。**v1.3 rev4 冻结候选（GPT建议131，2027-01-01）**：R4-01 `v13-version-binding.json` 的 `gpt_rulings` 数组重建为完整独立字符串（删除 rev3 的单字符碎片与重复条目；生成器改为每次运行确定性重建）+ 机械检查新增数组成员语义校验（类型/长度/无碎片/无重复/127–131 齐全有序）；R4-02 `ZombieObserver.finish()` 的 summary 改为原子封存（同目录临时文件 → `json.dump` → `flush` → `fsync` → `close` → `os.replace` → 目录 fsync；任何阶段失败删除临时文件、不留下含 `sealed: true` 的最终 summary；仅成功提交后才置 `sealed`）+ 单元测试补 4 类失败（部分写入 / fsync / close / replace）；R4-03 §3.9 明确六-A 隔离恢复授权为一次性、已消耗（2027-01-01 18:09:46 执行一次），发行版异常启动后隔离状态变化时保持 `BLOCKED_ENV`、不得继续构建，再次执行隔离恢复必须取得新的单独授权，不得引用已使用完毕的六-A 授权；R4-04 SHA 链、授权草案、机械检查报告重算。**v1.3 rev3 冻结候选（GPT建议130，2027-01-01）**：① entitlement 规则改 R-D（规则文件 `mode=gpt_other`，当前环境稳定 `BLOCKED_ENV`；不得以构建作探测；启用需另行方案 + 变更授权）；② keepalive 改为新身份（PID 4476 / cmdline `g3-r3-keepalive-v13-20270101 21600` / starttime ticks 1121920 / PPID 4454；2027-01-01 18:10:33 启动、2027-01-02 00:10:33 到期；旧 474 记录保留为历史），仅此一次经单独批准的建立，之后不得续期/重启/另起第二个；③ 隔离恢复一次（GPT130 六-A：`bash /root/g2/g1c_apply_isolation.sh`，SHA `63eac81f…`，2027-01-01 18:09:46 rc=0、六项复验 PASS、rp_filter all/eth0=0/0、allowlist 内只读连通性复核 PASS）并新增 §3.9 发行版约束 + precheck 核验 4b；④ driver：scope 创建后全部路径纳入最外层 try/finally，barrier 未释放即退出时 `systemctl stop` + 回读确认（返回码/异常、`systemctl show`、cgroup 消失），无法确认 → `SCOPE_STOP_UNCONFIRMED`；observer 封存异常（join 后仍存活 / summary 写入失败）记录 `seal_errors` 且不得记为 sealed；⑤ 术语统一为「六类运行环境核验（1–6）+ 一类版本绑定核验（0）」。**v1.3 草案 rev2（GPT建议129，2027-01-01）**：修复 precheck 变量名错误（P0-1）、daemon 端 network.host entitlement 构建前只读证明（P0-2，规则文件 `00-precheck/v13-entitlement-evidence-rule.json`，fail-closed）、代理监听精确绑定 `127.0.0.1:18080`（P0-3）；补严 Windows 身份文件 schema（P1-1）、预算时间下界与 mtime（P1-2）、keepalive 身份联合核验（P1-3）、daemon 资源身份对账（P1-4）、observer try/finally 统一封存 + 采样健康分类 + barrier 前确认采样（P1-5）、失败路径监听 diff（P1-6）、代理日志缺失不 PASS + allowed_decisions 也校验（P1-7）、BUILD_OK 不覆盖镜像信息（P1-8）；机械检查改为唯一编号并补控制流检查。\n> 任务编号：")

# ---- (2) §2.10 heading + D6 ----
t = rep(t,
        "### 2.10 基线修订、已披露偏离与新 run 边界（GPT107/108/121 裁定；D1/D2/D3/D4/D5）",
        "### 2.10 基线修订、已披露偏离与新 run 边界（GPT107/108/121/127/128 裁定；D1/D2/D3/D4/D5/D6）")
d5_start = "- **D5（r2 预算断采 → 新 run `g3-r3-20270101`，GPT121 裁定）**："
i = t.index(d5_start)
j = t.index("\n", i)
d6 = ("\n- **D6（r3 S06 三轮失败 → v1.3 局部修订，GPT建议127/128）**："
      "run `g3-r3-20270101` 的 v1.2 Gate B 执行中，S00–S05 按提交证据记录为 PASS；S06 三轮尝试均失败："
      "① attempt1：S1 写入 `STOPPED:OP_ZOMBIE_DETECTED`，并记录 `STOP_CONFIRMED`、`S1_STOP_RESULT ok=true`；该次监督失败必须保留，不得改判为无效尝试；"
      "② attempt2：构建命令 `timeout 840s` 返回 `rc=124`，构建取消；"
      "③ attempt3：构建命令 `timeout 840s` 返回 `rc=124`，构建取消。"
      "三轮记录均原样保留；S06 总体状态为 `BLOCKED`；S07–S13 为 `NOT STARTED`。"
      "GPT建议127决定采用方向 A：在不修改 v1.2 FINAL 的前提下，形成 v1.3 S06 局部修订。GPT建议128确定 S06 新时限为 OS `10800s`、构建命令 `timeout 10740s`；新增版本化脚本 `g3_build_v13.sh`、`g3_driver_v13.py`、`g3_s06_precheck_v13.sh`；S1 `OP_ZOMBIE_DETECTED` 保留原判定与 fail-closed 行为，并增加 scope 外只读进程状态观察记录。"
      "v1.3 不覆盖、不删除、不重写 v1.2 的 S00–S05 证据及 S06 attempts 1–3。v1.3 新脚本与 v1.2 原脚本使用独立文件名、独立 SHA-256 和独立绑定清单。v1.3 不继承 v1.2 Gate B 授权，必须由用户针对 v1.3 的精确版本和 SHA-256 重新授权。"
      "v1.3 本次授权范围仅为一次 S06 重试；S06 PASS 后，S07–S13 另行请求用户授权。"
      "**rev2（GPT建议129 退回·P0 未闭合 → 修订）**：precheck `VERDICT`/`VERD` 变量错误（P0-1）、entitlement 构建前只读证明（P0-2）、代理监听未精确验证 127.0.0.1（P0-3）已修；P1-1~P1-8 已修（见 §5.2 六类运行环境核验（1–6）+ 版本绑定核验（0）与 §3.9 S1 规则）。**rev3（GPT建议130）**：entitlement 规则 R-D，当前环境 `BLOCKED_ENV`（启用需另行方案 + 变更授权；不得以构建作探测）；keepalive 仅允许一次经单独批准的 S06 前置建立（PID 4476，21600 s），该进程启动后不得自行续期、重启或另起第二个，剩余 < 10920 s 仍 `BLOCKED_ENV`；keepalive 的启动本身不等于 S06 授权；隔离恢复一次已按 GPT130 六-A 执行并留证；§3.9 新增发行版约束；driver 补 scope 停止确认。**rev4（GPT建议131）**：`gpt_rulings` 数组重建并加语义检查；observer summary 原子封存；§3.9 明确六-A 一次性授权已消耗；entitlement 继续 R-D（BLOCKED_ENV）；不批准创建 docker-container builder；keepalive 4476 不续期自然到期。**rev5（GPT建议132）**：§2.2/§3.8/§3.9 隔离恢复授权语义统一（只读核验；恢复须独立未消耗授权）；目录 fsync 为封存必要条件；事件 C 隔离恢复一次已执行并留证（独立授权已消耗）；entitlement 继续 R-D（BLOCKED_ENV）、不建 builder；keepalive 4476 不续期自然到期。**v1.3 脚本 SHA 绑定（rev5 实际计算值）**：`g3_driver_v13.py` `%s`；`g3_build_v13.sh` `%s`；`g3_s06_precheck_v13.sh` `%s`；清单 `00-precheck/v13-script-sha256.txt` `%s`；原 `g3_driver.py` `6fb08a1d7314df203ccfa569faa710b83a569b77f8073291ad7214c72ff0e2c2`、原 `g3_build.sh` `d8307cd9331ecdee646d1f4b9ff7547c57480ea6e068613f7059bd6575fa3719` 不变。"
      % (SH["driver"], SH["build"], SH["precheck"], SH["manifest"]))
t = t[:j] + d6 + t[j:]

# ---- (3) §3.6 table + explanation ----
t = rep(t, "| S06 build | 900 | | S13 seal | 300 |", "| S06 build | 10800 | | S13 seal | 300 |")
t = rep(t,
        "容器实际运行总时长 ≤300s；启动+健康检查 ≤90s。任何一步超过 OS 期限 → OS 杀 cgroup + 记失败，不延期、不重跑绕过。",
        "容器实际运行总时长 ≤300s；启动+健康检查 ≤90s。任何一步超过 OS 期限 → OS 杀 cgroup + 记失败，不延期、不重跑绕过。\n\n"
        "**S06 v1.3 时间预算（GPT建议128）**：\n\n"
        "- systemd scope：`RuntimeMaxSec=10800`（3 小时）。\n"
        "- 构建命令：`timeout --signal=TERM --kill-after=45s 10740s docker buildx build ...`。\n"
        "- 命令超时点与 scope RuntimeMaxSec 之间保留 60 秒：\n"
        "  - 第 10740 秒：GNU timeout 发送 TERM；\n"
        "  - 最多再等待 45 秒；\n"
        "  - 若仍未退出，timeout 发送 KILL；\n"
        "  - 第 10800 秒：systemd scope RuntimeMaxSec 到期，按原 `KillMode=control-group` 约束终止 scope 中剩余进程。\n"
        "- 60 秒是终止余量，不是额外构建时间，不得将命令 timeout 写成 10800 秒。\n"
        "- watchdog WD 仍严格按 §3.2(3) 的真实单调时钟公式计算，OS 参数使用 10800；不得硬编码旧 WD。\n"
        "- driver 等待 scope client 的上限继续使用 `OS + 60`，由 OS 变量动态计算。\n"
        "- 不得延长、重启、绕过 watchdog/S1/S2 来获得额外构建时间。\n\n"
        "RuntimeMaxSec 对 scope 的作用是配置 scope 最大运行时间，超过后 scope 被终止并进入失败状态；本修订不改变这个监督机制。")

# ---- (4) §3.9 after §3.8 (before §四) ----
t = rep(t,
        "## 四、网络、数据获取与镜像固定",
        "### 3.9 v1.3 S06 局部修订与 S00–S05 证据继续有效性\n\n"
        "本 v1.3 仅针对 run `g3-r3-20270101` 的 S06 构建步骤进行局部修订，不重新执行 Gate 0、Gate A、S00–S05。\n\n"
        "1. v1.2 FINAL 保持冻结只读；其原始任务书、Gate 0、Gate A、Gate B 授权文本及 S00–S05 执行证据均不得覆盖、重写或删除。\n"
        "2. v1.2 S06 attempts 1–3 全部作为历史失败证据保留。\n"
        "3. v1.3 不改变 S00–S05 的：输入和输出；固定 commit 与 sparse checkout；Agent 输入包及数据边界；基础镜像 digest；ALLOW_GIT / ALLOW_REGISTRY；代理 v1.1.3 文件和 SHA；G1 隔离脚本和规则；Docker Engine 代理 drop-in；S04-early 资源基线；S05 pull 与 reused 判定。\n"
        "4. 原 v1.2 `00-precheck/script-hashes.txt` 保持原样，不把 v1.3 新脚本追加进去，不修改历史 SHA 记录。\n"
        "5. v1.3 新脚本使用独立文件名和 SHA-256 绑定文件（`00-precheck/v13-script-sha256.txt`、`00-precheck/v13-version-binding.json`）。\n"
        "6. 原 S00–S05 的 PASS 是历史执行结论；它不代表 v1.3 S06 执行时现场仍然有效。\n"
        "7. 因此 S06 开始前必须执行 `g3_s06_precheck_v13.sh`，重新确认预算监控、Docker Engine、BUILD 代理、G1 隔离、BuildKit 和 daemon 资源状态。\n"
        "8. 前置核验不通过时，S00–S05 的历史 PASS 不被撤销，但本次 S06 不能开始，状态为 `BLOCKED_ENV`。\n"
        "9. v1.3 不得通过重新运行 S00–S05 来修复或覆盖既有证据；如发现前五步的历史证据存在实质性问题，停止并提交 GPT 重新裁定。\n"
        "10. 本版本授权仅覆盖一次 S06 v1.3 重试；S06 PASS 后 S07–S13 仍须取得新的明确授权。\n\n"
        "**现场保全的额外限制**：PID 1442（BUILD 代理）、23164（Windows 预算监控）均为历史记录，不得直接写成「当前必然存活」；旧 keepalive 474（`sleep 14400`，15:03:38 → 19:03:38）已按 GPT建议130 ② 记录为历史。本次真正执行前必须分别核验：PID 23164 Windows 预算监控身份及采样；PID 1442 BUILD 代理身份及监听；keepalive v1.3（PID 4476，cmdline `g3-r3-keepalive-v13-20270101 21600`，starttime ticks 1121920，PPID 4454，2027-01-01 18:10:33 启动、2027-01-02 00:10:33 到期）身份与剩余时间：剩余有效时间至少需要覆盖 10800 秒的 S06 scope，加上 120 秒安全余量（≥ 10920 秒）；不足时只能 `BLOCKED_ENV`。keepalive 规则（GPT建议130 ②）：允许一次经单独批准的 S06 前置 keepalive 建立；该进程启动后不得自行续期、重启或另起第二个；keepalive 的启动本身不等于 S06 授权。**发行版约束（GPT建议130 ③；WSL2 各发行版共享同一网络命名空间，任一发行版的 sysctl 会改写全局值——2027-01-01 16:50:06 Ubuntu-24.04 误启动致 rp_filter 0→2 即为实例）**：S06 前确认 Ubuntu-24.04、docker-desktop 均为 Stopped（precheck 核验 4b）；所有 WSL 命令必须显式使用 `wsl.exe -d bench-pilot-disposable`；禁止使用不带 `-d` 的 wsl.exe 启动命令；S06 全程保持 Ubuntu-24.04、docker-desktop 为 Stopped；如发现其中任一发行版启动，立即停止 S06，记录时间和环境状态，重新检查共享网络命名空间的隔离状态；隔离状态发生变化时，保持 `BLOCKED_ENV`，不得继续构建；**隔离恢复授权均为一次性、独立授权、执行后即消耗：六-A（GPT建议130，2027-01-01 18:09:46 执行一次）已消耗；事件 C（GPT建议132 §二，2027-01-01 20:30:51 执行一次）已消耗；再次执行隔离恢复必须取得新的单独授权，不得引用任何已使用完毕的授权（六-A / 事件 C）或一般性的发行版启动要求（§2.2）作为授权依据（GPT建议131 R4-03 + GPT建议132 P0-1 / R5-01）；§2.2 仅规定「先只读核验：符合继续、不符 BLOCKED_ENV」，不构成自动恢复授权**。预算监控必须持续覆盖 S06 全程；任何断采均按原 S-4 规则处理。不能为了 S06 的 3 小时时限而重启预算监控、另起第二个实例或改变预算监控的历史身份。\n\n"
        "### S1 OP_ZOMBIE_DETECTED 调查规则（GPT建议128）\n\n"
        "1. 原 `/root/g1/g1e_s1.py` 文件 SHA、代码、阈值、轮询间隔、命令行参数全部不变。\n"
        "2. 不关闭 S1，不修改 Z 态判定，不增加忽略 PID / 忽略短暂 Z 态 / 延迟判定等例外。\n"
        "3. v1.3 删除 S06 buildx inspect 的 `| head -80` 管道，改为完整输出重定向，以消除该已知管道时序干扰因素（但不能据此认定它就是 attempt1 zombie 的根因；当前根因为 UNCONFIRMED）。\n"
        "4. driver 在 scope 外增加只读 zombie observer，50ms 采样 cgroup.procs 和对应 `/proc` 进程状态；记录 Z 态 PID、PPID、comm、cmdline、时间戳（`07-supervision/g3-06-build-v13/zombie-observer.jsonl` + `zombie-observer-summary.json`）。observer 的 `sampling_state`：线程/记录错误 → `SAMPLING_FAILED`；0 样本 → `NO_SAMPLES`（且 cgroup 不可读 → `SAMPLING_FAILED`）；**只有「中途缺口」**（cgroup 不可读之后又成功采样）→ `SAMPLED_CGROUP_DEGRADED`，scope 结束后 cgroup 消失属预期并单独计数上报；其余 → `SAMPLED`。driver `main()` 任何退出路径都封存 observer，`summary.json` 恰好一份完整 JSON；**scope 创建后的全部路径（cgroup 初始化、launcher 记录、observer 创建、采样、监督启动、barrier 释放）纳入最外层 try/finally；barrier 未释放即退出时执行 `systemctl stop` 并回读确认（记录返回码与异常、`systemctl show` 状态、scope cgroup 已消失；stop 返回 0 但 cgroup 仍存在不得判为已停止），无法确认时 summary 记录 `SCOPE_STOP_UNCONFIRMED`（原始原因保留在 `error_before_stop_confirmation`）**，避免 scope 内层忙等至 RuntimeMaxSec 并占住 unit 名；observer 封存异常（join(3 s) 后线程仍存活、summary 写入失败）记录 `seal_errors` 且不得记为 sealed，正常路径计入失败（`OBSERVER_SEAL_FAILED`）。**observer summary 采用原子封存（GPT建议131 R4-02 + GPT建议132 R5-02）：同目录临时文件 → `json.dump` → `flush` → 文件 `fsync` → `close` → `os.replace` → 目录 `fsync`；目录 `fsync` 为封存成功的必要条件（非 best-effort）——任何阶段（含目录 `fsync`）失败：删除临时文件、删除本次已替换出的最终 summary、记入 `seal_errors` 且不得 `sealed=True`**。\n"
        "5. observer 不调用 shell，不改变进程状态，不发送信号，不参与停止操作。\n"
        "6. S1 一旦再次触发 `OP_ZOMBIE_DETECTED`，立即按原规则写 block 文件、停止 S06；observer 仅用于事后分析，不能阻止或延迟 S1。\n"
        "7. 事后对齐：S1_FAULT_DETECTED 时间；observer 捕获的 Z 态时间；PID/PPID/cmdline；watchdog OP_EMPTY 时间；STOP_CONFIRMED 时间；op_rc 和 scope-final。\n"
        "8. 若 observer 捕获到与 S1 事件时间相符的 Z 态 PID，记录为 `CORRELATED`。\n"
        "9. 若 observer 未捕获到 Z 态，或时间/PID 无法关联，记录为 `INCONCLUSIVE`，不得写成 S1 误判。\n"
        "10. 若确认是 CLI/插件/管道的子进程回收时序，也只能作为根因分析结果记录，不得据此修改 S1 判定规则。\n\n"
        "## 四、网络、数据获取与镜像固定")

# ---- (5) §5.2 S06 build: replace the step list (items 1-6) with v1.3 flow ----
s06_start = t.index("- **S06 build（F-3 GPT100 裁定）**：")
s06_end = t.index("### 5.3 容器资源约束")
old_s06 = t[s06_start:s06_end]
new_s06 = """- **S06 build v1.3（GPT建议127/128；F-3 GPT100 裁定边界保留）**：
  安全边界不变：BUILD allowlist 不变，仍为原 8 个主机；`--network=host --allow network.host` 仅用于 S06 构建阶段 RUN；题目服务容器仍不得使用 host network；HTTP_PROXY/HTTPS_PROXY/NO_PROXY 的值不变；不修改 daemon 配置，不增加代理主机，不增加直连旁路；不执行 `start_docker.sh`，不挂载敏感目录或凭据。

  **S06 v1.3 构建流程**：
  1. 先完成 Windows 侧预算监控身份核验与新鲜度核验。
  2. 由 `g3_driver_v13.py` 建立独立 scope `g3-06-build-v13`，启动原 watchdog、S1、S2 和 first-cause watcher；确认全部心跳有效、block 文件不存在后才解除 barrier。
  3. scope 内首个操作必须执行：`bash "$EV/scripts/g3_s06_precheck_v13.sh"`
  4. 前置核验任一项目不通过：写明具体失败项；记录 `BLOCKED_ENV`；不启动 docker buildx build；不自动修复、不重启 Engine、不重新部署代理、不更改隔离。
  5. 前置核验全部 PASS 后，才执行：`bash "$EV/scripts/g3_build_v13.sh"`
  6. 构建命令：
```
timeout --signal=TERM --kill-after=45s 10740s docker buildx build \\
  --network=host --allow network.host \\
  --build-arg HTTP_PROXY=http://127.0.0.1:18080 \\
  --build-arg HTTPS_PROXY=http://127.0.0.1:18080 \\
  --build-arg NO_PROXY=localhost,127.0.0.1 \\
  -f "$EV/04-compose/Dockerfile.effective" \\
  -t bench-pilot-flagcmd/web_flag:g3 \\
  --load \\
  /root/g3-r3/build-context/
```
  构建退出码：0：继续原任务书要求的镜像身份、架构、OS、大小、代理访问域名、监听变化和资源记录核验；124：记录 BUILD_FAILED rc=124；其他非零：记录 BUILD_FAILED rc=<n>；BuildKit 拒绝 entitlement：记录 BLOCKED_ENV。
  不论构建成功还是失败，都必须完成只读的构建后对账、代理日志摘要、监听对比和资源状态采集。不得因为构建失败而跳过失败现场证据。不自动执行 prune、删除镜像、删除网络、删除缓存或清理历史证据。
  本次 v1.3 授权仅允许一次 S06 执行。任何失败均停止，交 GPT 复核；不得自行重复第三次、第四次尝试。

  **S06 前置核验（`g3_s06_precheck_v13.sh`，只读、fail-closed；六类运行环境核验（1–6）+ 一类版本绑定核验（0），另含 keepalive 与发行版约束）**：核验 0 脚本版本与 SHA 绑定（三个新脚本 SHA 与 `00-precheck/v13-script-sha256.txt` 比对；原脚本 SHA 不变；任一不一致 → `BLOCKED_ENV`）；核验 1 Windows 预算监控（state：PID=23164、`proc_start_utc_filetime`=134432544319860552、status 正常、**`0 ≤ ts age ≤ 10 s` 且 `0 ≤ mtime age ≤ 10 s`（未来时间戳/时区缺失/过期均失败）**；Windows 身份文件 `08-budget/budget-monitor-process-check.json` 由 Windows 编排层写入，**WSL 侧核验完整 schema**：`process.PID`==23164、`process.proc_start_utc_filetime`==134432544319860552、`ExecutablePath`==Gate 0 记录、`Name/ProcessName`==python.exe、`CommandLine` 含 `g1e_budget_monitor.py` 且 `--log`/`--state` 指向本 run `08-budget/`、文件 mtime ≤300 s、`ok==true` 且 `matches_gate0_record==true`；任一字段缺失/不符 → `BLOCKED_ENV`，不得只信任布尔值）；核验 2 Docker Engine（docker.service / docker.socket / containerd.service 均 active；ServerVersion=29.10.2；记录 Architecture/CgroupVersion/socket/TCP/npipe）；核验 3 BUILD 代理身份和监听（PID=1442、starttime=24127；**精确断言 `ss -lntp` 本地地址列 == `127.0.0.1:18080` 且属 PID 1442，且该 PID 在 18080 上无其他绑定地址（0.0.0.0/:: 一律失败）**；cmdline=/root/g3/g3_allowlist_proxy.py --port 18080 …、proxy_start allowlist 恰为原 8 主机、idle_timeout=600.0；不允许自动重启代理或改 allowlist；代理脚本 `/root/g3/g3_allowlist_proxy.py` SHA==`de4e6357…481ae`；proxy_start 行按 JSON 解析核对（allow 集合恰为原 8 主机、port 18080、`idle_timeout`==600.0），不做字符串/正则匹配）；核验 4 G1 隔离状态（原 §2.2 六项只读检查：`g1c_apply_isolation.sh` SHA / rule 100 / main 无默认路由 / table 100 default / IPv6 仅 link-local / rp_filter all,eth0 = 0,0；只检查，不重新应用；失败信息指明具体不符项；缺失/不一致 → `BLOCKED_ENV`）；核验 5 BuildKit / buildx（5a：完整记录 `docker buildx version` / `docker buildx inspect` / daemon.json / docker.service Environment；预期 v0.39.1 / driver docker / Status running / BuildKit v0.35.2 / daemon.json 不存在；**5b（P0-2，GPT建议129）：daemon 端 network.host entitlement 必须在构建前以只读证据确认**——precheck 记录 dockerd cmdline / systemd ExecStart / drop-ins / daemon.json / buildkitd.toml 存在性，并按规则文件 `00-precheck/v13-entitlement-evidence-rule.json` 的 `mode`/`match` 判定；规则文件缺失或 mode 未获 GPT 确认或证据不匹配 → `BLOCKED_ENV`；**不得以构建作为探测手段**；**GPT建议130 ① 裁定：R-A 不接受，采用 R-D**——当前环境（docker 驱动、Docker 29.10.2：`dockerd --help` 无 entitlement 标志、无 daemon.json、无 buildkitd 配置）无法给出可读的 daemon 侧证明，规则文件 `mode=gpt_other`，核验 5b 稳定判 `BLOCKED_ENV`；不得为了让 precheck 通过而修改 daemon 配置、创建新 builder 或改变 BuildKit driver；如以后确要启用 entitlement，另行提交具体方案与变更授权；precheck 中 `none_required` 无 PASS 路径（仅 `dockerd_execstart` / `buildkitd_config` / `buildx_builder_flags` 三种正向证明模式，且须规则文件另行裁定并真实存在证据）；R-A 被否的只读依据保留在规则文件与 `entitlement-capability-probe-20270101T181129/probe.txt`）；核验 6 daemon 资源状态（**身份对账而非数量**：网络 ID/名称/驱动/作用域逐项 == S04-early 基线 `docker-resource-baseline.txt`（ID 以 12 位前缀比对：基线为 12 位、`--no-trunc` 为 64 位）；镜像 ID 集合 == `docker-image-baseline.json` 且 pinned 镜像 **`RepoDigests` 含 `python@sha256:7daf79…e332`**（不以 `.Id` 代替）；无容器/无卷；目标 tag 必须仍不存在；build cache 字节数 基线 vs 当前 均记录且相等，不等则需可解释否则 `BLOCKED_ENV`；不得自动 prune）。
  前置核验成功的唯一出口：`S06_PRECHECK=PASS`（六类运行环境核验 1–6、版本绑定核验 0、keepalive 与发行版约束全部通过才可写入；不允许「部分通过」「人工忽略」「warning but continue」）。输出目录 `03-image/build-v13-precheck/`（precheck-v13.txt / precheck-v13.json / script-sha256-check.txt / budget-monitor-check.json / engine-check.txt / proxy-check.txt / isolation-check.txt / buildx-check.txt / daemon-state-check.txt / daemon-reconcile.json / keepalive-check.txt）。**keepalive v1.3 身份联合核验（P1-3 + GPT建议130 ②）**：PID==4476、state≠Z、cmdline 精确 == `g3-r3-keepalive-v13-20270101 21600`（唯一 argv0；不凭 `sleep` 认定身份，必须与新启动记录 `00-precheck/gateB-pre-s00/keepalive-v13-20270101T181033/keepalive-v13.json` 联合核验）、starttime（`/proc/4476/stat` 第 22 字段，CLK_TCK=100）== 1121920、PPID == 4454（启动该 keepalive 的 wsl.exe 会话 `/init`；该 `/init` 退出后重挂为 1 亦接受并记录）、带该 tag 的进程恰为 1 个、剩余 ≥ 10920 s（总时长 21600 s，2027-01-02 00:10:33 到期）；旧 keepalive 474 仅作历史记录；以上连同推算启动时间一并写入 `keepalive-check.txt`；任一不符 → `BLOCKED_ENV`（不得自行续期/重启/另起第二个）。**发行版约束核验（核验 4b，GPT建议130 ③）**：`wsl.exe -l -v` 须显示 Ubuntu-24.04、docker-desktop 均 Stopped 且 bench-pilot-disposable Running；读取失败或不符 → `BLOCKED_ENV`。

"""
t = t[:s06_start] + new_s06 + t[s06_end:]

# ---- (6) §7.2 S06 table row ----
t = rep(t,
        '| S06 | g3-06-build | 900 | ALLOW_BUILD | `bash "$EV/scripts/g3_build.sh"` | ⑦ |',
        '| S06 | g3-06-build-v13 | 10800 | ALLOW_BUILD | `python3 "$EV/scripts/g3_driver_v13.py" 06`（scope 内先运行 `g3_s06_precheck_v13.sh`，通过后运行 `g3_build_v13.sh`） | ⑦ |\n\n'
        '注：`g3-06-build-v13` 是新 scope / 日志单元名称，避免覆盖旧的 `g3-06-build-attempt1/2/3` 证据。S06 v1.3 仅一次执行；原 v1.2 `g3-06-build` 行由本行取代（历史 attempts 保留）。')

# ---- (7) §7.2 g3_build.sh description -> g3_build_v13.sh ----
gb_start = t.index("- **g3_build.sh（S06）**：")
gb_end = t.index("\n", gb_start)
new_gb = ("- **g3_build_v13.sh（S06 v1.3，取代原 `g3_build.sh` 说明；原脚本文件保留、SHA 不变）**："
          "① 首先执行 `g3_s06_precheck_v13.sh`；前置核验非零退出即停止，不得执行 buildx；"
          "② 确认 `Dockerfile.effective` 与 `/root/g3-r3/build-context/` 已存在；缺失即 `BLOCKED_ENV`，不得在 S06 中调用 S07 的 `g3_compose_effective.py` 代替；"
          "③ 记录构建前 `ss -lntup`；"
          "④ 记录完整 `docker buildx version` / `docker buildx inspect` / daemon.json / docker.service Environment；不得使用 `| head`；"
          "⑤ 执行 §5.2 固定构建命令，timeout=10740s、TERM 后 45s KILL，scope OS=10800s；"
          "⑥ 记录 build log、build_rc、build-result；"
          "⑦ 无论成功失败，均保存代理日志摘要、实际访问域名、构建后监听清单（`ss-after.txt` + `ss-diff.txt` 在成功与失败两条路径均生成）、docker system df、docker ps/images/networks/volumes 对账；**代理日志缺失/为空/含不可解析行 → 摘要 `INCOMPLETE`（绝不 PASS）；`allowed_decisions` 与连接结束目标均须 ∈ BUILD allowlist；摘要非 PASS 时构建成功状态不得覆盖该失败**；"
          "⑧ 仅成功时记录 built-image-id 和 image inspect（`BUILD_OK` 追加写入，不覆盖镜像身份行）；"
          "⑨ 失败不清理、不 prune、不覆盖历史 attempt；"
          "⑩ S06 不执行 S07–S13 的业务步骤。"
          "**代理日志统计口径（v1.3）**：实际连接结束事件（normal_eof / idle_timeout_close / relay_error）的目标只允许原 BUILD allowlist 主机；代理拒绝事件（deny）单独记录、不计为成功出站连接、也不得被忽略。"
          "为什么要求 S06 不再自动调用 `g3_compose_effective.py`：原脚本有一个 fallback（Dockerfile.effective 不存在时调用 g3_compose_effective.py），但任务书将该脚本定义为 S07；S06 不应在自己的步骤中执行 S07 的工作。v1.3 将其改为前置文件存在性检查，缺失则阻断，避免步骤边界混淆。")
t = t[:gb_start] + new_gb + t[gb_end:]

# ---- (8) §8 stop-condition table additions ----
t = rep(t,
        "| 目标 tag `bench-pilot-flagcmd/web_flag:g3` 已存在于 S04 基线 / tag 归属无法证明 | `BLOCKED_CLEANUP`（不覆盖、不强制删；记录基线值 / Image ID） |",
        "| 目标 tag `bench-pilot-flagcmd/web_flag:g3` 已存在于 S04 基线 / tag 归属无法证明 | `BLOCKED_CLEANUP`（不覆盖、不强制删；记录基线值 / Image ID） |\n"
        "| S06 v1.3 前置核验任一项失败 / 新旧脚本 SHA 不匹配 / 预算监控身份或新鲜度无法确认 | `BLOCKED_ENV` |\n"
        "| S06 v1.3 预算监控剩余覆盖时间不足 / keepalive 剩余时间不足（< 10920 s） | `BLOCKED_ENV` |\n"
        "| S06 v1.3 再次触发 S1 `OP_ZOMBIE_DETECTED` | `S1_FAILED`，停止本次 S06 |\n"
        "| S06 v1.3 构建命令超时退出 124 | `BUILD_FAILED` |\n"
        "| S06 v1.3 构建其他非零退出 | `BUILD_FAILED` |")
t = rep(t,
        "任一失败不得自动换题、扩大 allowlist、降低安全限制、跳过验收出口或覆盖历史失败记录。",
        "任一失败不得自动换题、扩大 allowlist、降低安全限制、跳过验收出口或覆盖历史失败记录。不要把 OP_ZOMBIE_DETECTED 降级为警告；也不要把 BUILD_FAILED 归类成环境通过。")

# ---- (9) §9 ⑦ supplement ----
t = rep(t,
        "BuildKit host 网络仅 S06 |",
        "BuildKit host 网络仅 S06。**S06 v1.3 必须同时满足**：v1.3 任务书、授权文本、脚本 SHA 绑定一致；S06 前置核验（运行环境 1–6 + 版本绑定 0 + keepalive + 发行版约束）全部 PASS；Windows 预算监控 PID 与启动身份匹配且采样新鲜；keepalive v1.3 身份与剩余时间满足本次 OS 期限；scope OS=10800、build timeout=10740、TERM/KILL 余量配置正确；watchdog/S1/S2 均正常退出，且没有 block 文件；构建成功，镜像 ID / digest / 架构 / OS / 大小可核验；构建实际访问域名均符合原 BUILD allowlist；直连负向验证、网络隔离证据和监听变化核验符合原任务书。三轮历史失败不删除、不覆盖，也不能作为 v1.3 的 PASS 证据 |")

# ---- (10) §10.1 version table additions (after GPT123 row) ----
t = rep(t,
        "| **GPT101 四项 P0 修订** |",
        "| **GPT127 阻塞裁定（v1.2 Gate B S06）** | S06 attempts 1–3 全部保留为失败；S06 BLOCKED；S07–S13 NOT STARTED；选择方向 A，v1.3 仅修订 S06；S00–S05 只读保留并增加 S06 前置复核；v1.3 不继承 v1.2 Gate B 授权 |\n"
        "| **GPT128 v1.3 S06 修订** | S06 OS=10800s、build timeout=10740s、TERM/KILL=45s、保留 60s scope 余量；新增 3 个版本化脚本；S1 zombie 只读诊断（scope 外 observer）；本次授权仅覆盖一次 S06 重试 |\n"
        "| **GPT129 v1.3 rev1 复核（退回·P0 未闭合）** | 3 P0 + 8 P1；机械检查需唯一编号与控制流（~90–110 项）+ 静态语法；不得冻结/授权/运行 S06；提交完整草案包 |\n"
        "| **GPT130 v1.3 rev2 复核与三项裁定** | entitlement：R-A 不接受、采用 R-D，当前环境 BLOCKED_ENV；新 keepalive 21600 s 批准一次并更新身份绑定；隔离恢复批准一次（绑定 SHA 原脚本）；§3.9 增发行版约束；driver finally 兜底 stop 设计接受、须补停止确认；99 项机械检查颗粒度足够；S06 构建不批准；提交 rev3 冻结候选 |\n"
        "| **GPT131 v1.3 rev3 最终审查（NEEDS SMALL REVISION）** | 主体设计接受、最终冻结暂缓（rev4 修订后复审）；R4-01 gpt_rulings 数组修复 + 语义检查；R4-02 observer summary 原子封存 + 部分写入/关闭失败测试；R4-03 §3.9 六-A 一次性授权已消耗、再次恢复须重新授权；R4-04 重算 SHA 链/授权草案/机械检查报告；不批准创建 docker-container builder；keepalive 4476 不续期自然到期；S06 NOT AUTHORIZED |\n"
        "| **GPT132 v1.3 rev4 冻结审查（NEEDS SMALL REVISION）** | R4-01/R4-03/R4-04 PASS、R4-02 部分通过；R5-01 统一 §2.2/§3.8/§3.9 隔离恢复授权语义（只读核验；恢复须独立未消耗授权）；R5-02 目录 fsync 失败语义明确并补测试；事件 C 批准一次新的独立隔离恢复；entitlement 维持 R-D、不建 builder；keepalive 不续期；S06 NOT AUTHORIZED；rev5 后提交新的冻结候选 |\n"
        "| **GPT101 四项 P0 修订** |")
t = rep(t,
        "| 版本来源 | v0.1(GPT98)→",
        "| 版本来源 | v0.1(GPT98)→")

# ---- (11) §10.2 authorization rule: add v1.3 clause ----
t = rep(t,
        "- G3 执行授权仅覆盖 Flag Command 单题闭环，不自动授权：",
        "- **v1.3 续执行授权（GPT建议127/128）**：v1.3 不继承 v1.2 Gate B 授权；须用户针对 v1.3 任务书与三个新脚本的精确 SHA-256 重新明确授权；授权范围仅为**一次** S06 v1.3 前置核验 + 构建重试（`确认授权 G3 r3：仅按已冻结且 SHA-256 已绑定的 G3 v1.3 任务书，对 run g3-r3-20270101 执行一次 S06 v1.3 前置核验及构建重试。仅在前置核验全部 PASS 时允许启动构建；任何失败均停止并提交 GPT 复核。本次不授权 S07–S13。`）；S06 PASS 后 S07–S13 另行授权。\n"
        "- G3 执行授权仅覆盖 Flag Command 单题闭环，不自动授权：")

# ---- (12) §10.3 current status table rewrite ----
old_103_start = t.index("### 10.3 当前状态")
old_103_end = t.index("\n---\n*ZCode 主会话", old_103_start)
new_103 = """### 10.3 当前状态
| 项 | 状态 |
|---|---|
| v1.2 FINAL | 已冻结，只读 |
| Gate 0 | PASS（历史证据保留） |
| Gate A | PASS（历史证据保留） |
| S00–S05 | 原始证据只读保留；待 v1.3 S06 前置核验确认继续有效 |
| S06 v1.2 attempts 1–3 | FAILED，历史记录保留 |
| S06 v1.3 | NOT AUTHORIZED（不得启动） |
| entitlement（GPT130 ①） | R-D：当前环境 BLOCKED_ENV；启用需另行方案 + 变更授权 |
| 隔离恢复（GPT130 六-A） | 已执行一次（**一次性授权已消耗，不得自动重复**；再次执行须新的单独授权——GPT建议131 R4-03）：2027-01-01 18:09:46 rc=0、六项复验 PASS、rp_filter all/eth0=0/0、allowlist 内只读连通性复核 PASS；证据 `00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946/` |
| 隔离恢复 事件 C（GPT建议132 §二，独立一次性授权） | 已执行一次并消耗：2027-01-01 20:30:51 rc=0、六项复验 PASS、rp_filter all/eth0 2/0→0/0、allowlist 连通性复核 4 主机 TCP_CONNECT_OK、`TcpExtIPReversePathFilter` 28→28、代理 1442 仍监听 127.0.0.1:18080；证据 `00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051/`（另两次执行前中止记录 T202933 / T203031，未执行脚本） |
| GPT132（rev4 审查） | 最终冻结暂缓，修订后复审（rev5）；事件 C 隔离恢复批准一次（独立授权，已执行并消耗）；entitlement 维持 R-D、不建 builder；keepalive 不续期；S06 NOT AUTHORIZED |
| keepalive（GPT130 ②） | 新 PID 4476（21600 s）已按批准建立一次；旧 474 为历史记录；**GPT131：不续期、不重启、不另起第二个，允许自然到期（2027-01-02 00:10:33）；到期后 S06 保持 BLOCKED_ENV** |
| GPT131（rev3 审查） | 最终冻结暂缓，修订后复审（rev4）；创建 docker-container builder 不批准；entitlement 继续 R-D |
| S07–S13 | NOT STARTED |
| v1.3 任务书 | rev5 冻结候选，待 GPT 最终冻结审查；未授权 |
| v1.3 授权 | 尚未取得 |
| Docker Engine 启动 / 镜像拉取·构建 / Flag Command 容器 / Agent / 真实模型 | v1.3 未授权（现场保全中：Engine active / BUILD 代理 / 预算监控 按裁定保持） |
| 1b / P3 / 发行版销毁 | NOT AUTHORIZED |
"""
t = t[:old_103_start] + new_103 + t[old_103_end:]

# ---- (13) footer ----
t = rep(t,
        "*ZCode 主会话，2027-01-01；外部 Docker 试跑 · 阶段 B · G3 第 2 题 Flag Command 单题任务书 v1.2 FINAL（GPT建议123 = TASKBOOK FINAL ACCEPTED；已冻结）。*",
        "*ZCode 主会话，2027-01-01；外部 Docker 试跑 · 阶段 B · G3 第 2 题 Flag Command 单题任务书 v1.3 草案（基于 v1.2 FINAL `a7afa91f…79d4dc` 按 GPT建议127/128 作 S06 局部修订；草案·未冻结·未授权）。*")


# ---- (14) rev5 (GPT建议132 R5-01): §2.2 / §3.8 ②→③ / §7.2 S00 isolation-recovery authorization semantics ----
t = rep(t, r'''每次发行版启动后：核脚本 SHA-256（`/root/g2/g1c_apply_isolation.sh` + **G3 专用代理 `/root/g3/g3_allowlist_proxy.py`**；原 `/root/g2/g1c_allowlist_proxy.py` 与 `/root/g1/…` 保留只读记录、不启动）→ `bash /root/g2/g1c_apply_isolation.sh` → 复验（rule 100 `fwmark 0x1`→table 100；main 无默认路由；`ip route show table 100` 有 `default via 172.18.16.1`；IPv6 仅 link-local；rp_filter all/eth0=0/0）。任一不符 → `BLOCKED_ENV`。''', r'''每次发行版启动后：**首先只读核验**脚本 SHA-256（`/root/g2/g1c_apply_isolation.sh` + **G3 专用代理 `/root/g3/g3_allowlist_proxy.py`**；原 `/root/g2/g1c_allowlist_proxy.py` 与 `/root/g1/…` 保留只读记录、不启动）**与六项隔离状态**（rule 100 `fwmark 0x1`→table 100；main 无默认路由；`ip route show table 100` 有 `default via 172.18.16.1`；IPv6 仅 link-local；rp_filter all/eth0=0/0）。**六项全部符合 → 继续后续流程；任一项不符合 → 立即 `BLOCKED_ENV`，不得继续。执行隔离恢复脚本 `bash /root/g2/g1c_apply_isolation.sh` 必须有独立、有效且尚未消耗的授权；不得将历史授权、已消耗授权或一般性的发行版启动要求（本条）解释为隔离恢复授权（GPT建议132 P0-1 / R5-01；以 §3.9 授权边界为准）**。''')
t = rep(t, r'''**②→③ 之间（WSL 发行版启动后、任何 Gate 0 WSL 操作前，§2.2）**：`bench-pilot-disposable` 已随宿主重启（2027-01-01 11:57:37）停止 → 首条 WSL 操作触发启动后，立即按 §2.2 ①：核脚本 SHA → `g1c_apply_isolation.sh` → 六项隔离复验 PASS，并记录证据（`$EV/00-precheck/gate0-env-normalize/`）；未 PASS 不得继续任何 WSL 操作（`BLOCKED_ENV`）；''', r'''**②→③ 之间（WSL 发行版启动后、任何 Gate 0 WSL 操作前，§2.2）**：`bench-pilot-disposable` 已随宿主重启（2027-01-01 11:57:37）停止 → 首条 WSL 操作触发启动后，立即按 §2.2 ① **只读**核脚本 SHA 与六项隔离状态并记录证据（`$EV/00-precheck/gate0-env-normalize/`）；六项全部符合 → 继续；任一不符 → `BLOCKED_ENV`，不得继续任何 WSL 操作；**只有取得独立、有效且尚未消耗的隔离恢复授权，才可执行 `bash /root/g2/g1c_apply_isolation.sh`（GPT建议132 P0-1 / R5-01；以 §3.9 授权边界为准；本条为历史 Gate 0 步骤描述，不构成恢复授权）**；''')
t = rep(t, r'''`bash /root/g2/g1c_apply_isolation.sh`；输出 `00-precheck/isolation-rules.txt`''', r'''`bash /root/g2/g1c_apply_isolation.sh`（v1.3 注：S00 已在本 run 执行完毕、v1.3 不重跑 S00；该行是历史 S00 脚本行为描述，不得作为任何隔离恢复授权的依据——隔离恢复须按 §2.2 / §3.9 的单独授权规则，GPT建议132 R5-01）；输出 `00-precheck/isolation-rules.txt`''')

# sanity: v1.2-only markers that must NOT survive in the current-version regions
dst.write_text(t, encoding="utf-8")
b = dst.read_bytes()
print("wrote", dst.name, len(b), "bytes", hashlib.sha256(b).hexdigest())
