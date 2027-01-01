# S1 `OP_ZOMBIE_DETECTED` 调查条款（v1.3；GPT建议128 §三）· 2027-01-01

> 本文件为 v1.3 草案 §3.9 末「S1 OP_ZOMBIE_DETECTED 调查规则」的独立副本，便于复核；正文与任务书逐字一致。
> 事实边界（attempt1，2027-01-01）：S1 于 15:07:42.624156 报 OP_ZOMBIE_DETECTED；15:07:43.077822 watchdog 报 OP_EMPTY；15:07:43.633681 S1 报 STOP_CONFIRMED；S1_STOP_RESULT ok=true；op 退出码 -15；当时执行序列含 `docker buildx version` 与 `docker buildx inspect | head -80`。**未记录到触发 S1 的具体 PID/PPID/cmdline 与完整状态变化 → 根因 UNCONFIRMED。**

### S1 OP_ZOMBIE_DETECTED 调查规则（GPT建议128）

1. 原 `/root/g1/g1e_s1.py` 文件 SHA、代码、阈值、轮询间隔、命令行参数全部不变。
2. 不关闭 S1，不修改 Z 态判定，不增加忽略 PID / 忽略短暂 Z 态 / 延迟判定等例外。
3. v1.3 删除 S06 buildx inspect 的 `| head -80` 管道，改为完整输出重定向，以消除该已知管道时序干扰因素（但不能据此认定它就是 attempt1 zombie 的根因；当前根因为 UNCONFIRMED）。
4. driver 在 scope 外增加只读 zombie observer，50ms 采样 cgroup.procs 和对应 `/proc` 进程状态；记录 Z 态 PID、PPID、comm、cmdline、时间戳（`07-supervision/g3-06-build-v13/zombie-observer.jsonl` + `zombie-observer-summary.json`）。
5. observer 不调用 shell，不改变进程状态，不发送信号，不参与停止操作。
6. S1 一旦再次触发 `OP_ZOMBIE_DETECTED`，立即按原规则写 block 文件、停止 S06；observer 仅用于事后分析，不能阻止或延迟 S1。
7. 事后对齐：S1_FAULT_DETECTED 时间；observer 捕获的 Z 态时间；PID/PPID/cmdline；watchdog OP_EMPTY 时间；STOP_CONFIRMED 时间；op_rc 和 scope-final。
8. 若 observer 捕获到与 S1 事件时间相符的 Z 态 PID，记录为 `CORRELATED`。
9. 若 observer 未捕获到 Z 态，或时间/PID 无法关联，记录为 `INCONCLUSIVE`，不得写成 S1 误判。
10. 若确认是 CLI/插件/管道的子进程回收时序，也只能作为根因分析结果记录，不得据此修改 S1 判定规则。

---
*ZCode 主会话，2027-01-01。*
