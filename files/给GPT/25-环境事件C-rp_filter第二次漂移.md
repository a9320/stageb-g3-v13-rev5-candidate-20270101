# 环境事件 C · rp_filter 第二次漂移（2027-01-01 18:26 左右，非 ZCode 操作；按 GPT建议131 R4-03 未重新恢复）

## 事实

| 时间 | 事实 | 来源 |
|---|---|---|
| 18:09:46 | 六-A 隔离恢复执行一次：rc=0，六项复验 PASS，rp_filter all/eth0 = 0/0 | `00-precheck/gateB-pre-s00/isolation-recovery-gpt130-20270101T180946/{post.txt,verify.txt,connectivity-post-recovery.txt}` |
| 18:21:28 | 沙箱干跑 #4 核验 4 PASS（`rp_filter 00`） | `_gateB-helper/precheck-dryrun-sandbox/run4-182128/out/precheck-v13.txt` |
| **18:26:11** | `D:\WSL\Ubuntu-24.04\ext4.vhdx` 修改时间 = 2027-01-01 18:26:11（该发行版在 16:50 事故后被 `wsl -t` 停为 Stopped；其磁盘此后被写入 → **Ubuntu-24.04 在 18:26 左右被再次启动并停止**） | `ls -la --time-style=full-iso D:/WSL/Ubuntu-24.04/` |
| 20:08:43 | 沙箱干跑 #5 核验 4 FAIL：`rp_filter all=2 eth0=0`（`-- rp_filter all/eth0 --` 后为 `2` `0`）；其余：核验 0/2/3/4b/5a/6、keepalive v1.3 均 PASS | `_gateB-helper/precheck-dryrun-sandbox/run5-200843/out/{isolation-check.txt,precheck-v13.txt}` |

## ZCode 在 18:21–20:08 之间的全部 WSL 操作（均显式 `-d bench-pilot-disposable`）

18:21:28 沙箱干跑 #4（`wsl.exe -d bench-pilot-disposable -e bash -c …`）→ 18:2x 复制干跑证据（`cp` 到 /mnt/d，同一 `-d` 调用）→ 18:35 WORK_LOG/记忆（Windows 侧）→ 19:41–19:55 rev3 包组装/pack/上传（Windows 侧 + GitHub）→ 19:59–20:08 读 GPT131、改脚本/生成器（Windows 侧）→ 20:08:33 单元测试 rev3/v4（`-d bench-pilot-disposable`）→ 20:08:43 干跑 #5（`-d`）。**未启动 Ubuntu-24.04 / docker-desktop，未执行任何 sysctl、隔离脚本或 Docker 配置变更。**

## 当前状态（20:09 只读复核）

- `wsl -l -v`：Ubuntu-24.04 Stopped；docker-desktop Stopped；bench-pilot-disposable Running。
- VM 未重启（boot 2027-01-01 15:03；uptime 14,084 s）；dockerd pid 1000（ExecMainStartTimestamp 15:06:43）；代理 pid 1442（starttime tick 24127，监听 127.0.0.1:18080）；keepalive 4476（ticks 1121920，PPID 4454，state S）；预算监控 23164 运行。
- `net.ipv4.conf.all.rp_filter = 2`（eth0 = 0，default = 2，docker0 = 2）；rule 100 / table 100 / main 无默认路由 / IPv6 仍与恢复后一致（仅 rp_filter all 一项失配）。

## 处置（GPT建议131 R4-03）

- 六-A 隔离恢复授权为一次性、已消耗 → **不重新应用隔离**；保持 `BLOCKED_ENV`，不得继续构建；再次执行隔离恢复须取得新的单独授权。
- 未续期/重启/另起 keepalive；未启动 S06；未改 Docker 配置。
- 待用户确认：18:26 左右是否手动启动过 Ubuntu-24.04，或是否有其他会话/工具执行了不带 `-d` 的 `wsl` 命令 / 启动了 Docker Desktop。

## 后续（2027-01-01 20:30 更新）

- **GPT建议132 §二 批准一次新的独立隔离恢复** → 2027-01-01 20:30:51 在 bench-pilot-disposable 内执行一次 `bash /root/g2/g1c_apply_isolation.sh`：rc=0、六项复验 PASS、rp_filter all/eth0 2/0→0/0、SO_MARK 0x1 连通性 4/4 OK、`TcpExtIPReversePathFilter` 28→28、代理 1442 仍监听 127.0.0.1:18080。记录见 `G3-隔离恢复-事件C-记录-20270101.md`；证据 `00-precheck/gateB-pre-s00/isolation-recovery-eventC-20270101T203051/`（独立事件记录，不覆盖六-A）。该授权已消耗。
- **Ubuntu-24.04 实际运行区间**：`D:/WSL/Ubuntu-24.04/ext4.vhdx` mtime 18:26:11（第一次写入）与 **20:11:16**（第二次写入/停止）→ Ubuntu-24.04 约 18:26 启动、运行至约 20:11 停止（约 1h45m）。启动来源仍待用户确认。
- **互操作副作用**：Ubuntu-24.04 停止后 bench-pilot 内互操作 `wsl.exe` 失效（`/proc/sys/fs/binfmt_misc` 无 WSLInterop；Exec format error）；precheck 核验 4b 因此返回 `WSL_LIST_UNAVAILABLE` → `BLOCKED_ENV`（fail-closed；干跑 #6 实测）。未修改 binfmt；是否让核验 4b 回退到 Windows 侧采集文件留待后续裁定。

---
*ZCode 主会话 · 2027-01-01 · 如实记录，不修复、不续期、不重新应用隔离*
