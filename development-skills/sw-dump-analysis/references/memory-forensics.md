# 完整内存镜像取证

本专题用于已有内存镜像的离线事件响应和授权恶意软件分析。支持 Windows raw/MDMP、Linux LiME/raw/ELF、macOS 现场以及 VMware/VirtualBox/QEMU/Hyper-V 导出的内存状态。实时采集需要明确授权、管理员/root 权限和现场保存位置，不由“分析已有镜像”自动授权。

## 前置记录

记录镜像哈希、格式、采集时间和时区、操作系统/版本、架构、主机身份、采集工具、是否压缩/截断、Volatility 版本、符号/ISF 来源和输出目录。原始镜像只读；报告、插件输出和导出对象写到独立分析目录。镜像可能含凭据、Cookie、Token、私钥、用户数据、内部地址和恶意载荷，报告只摘必要且脱敏的证据。

## Volatility 3 基本入口

```text
vol -f memory.raw <plugin>
vol -f memory.raw -s <symbol-path> windows.pslist
```

使用前确认 `vol`/Volatility 3 和目标系统插件可用；不自动安装 `volatility3`、下载符号或联网补齐环境。插件失败、缺页、缺符号、格式不兼容和输出截断都要记录，不能当作没有对象或没有异常。

## Windows 插件分流

### 进程和身份

```text
vol -f memory.raw windows.pslist
vol -f memory.raw windows.pstree
vol -f memory.raw windows.psscan
vol -f memory.raw windows.cmdline
vol -f memory.raw windows.envars --pid <PID>
```

对比 active process list 和 pool scan，检查隐藏/退出进程、父子关系、命令行、环境和 PID。进程名、PID 或路径单独不能证明责任归属，要和模块、网络、时间线和日志对齐。

### 网络

```text
vol -f memory.raw windows.netscan
vol -f memory.raw windows.netstat
```

记录本地/远端地址、端口、协议、状态、PID 和时间证据；网络连接不能单独证明 C2，需要域名、进程、载荷和同期日志等反证。

### DLL、模块和注入

```text
vol -f memory.raw windows.dlllist --pid <PID>
vol -f memory.raw windows.ldrmodules
vol -f memory.raw windows.modules
vol -f memory.raw windows.moddump --pid <PID>
vol -f memory.raw windows.malfind
vol -f memory.raw windows.vadinfo --pid <PID>
vol -f memory.raw windows.vadyarascan --yara-rules <rules.yar>
```

检查隐藏模块、映射关系、可执行私有内存、保护属性、注入线索和 YARA 命中。`malfind`、RWX 区域或可疑字符串是候选证据，不自动等同于恶意注入。

### 注册表、文件和用户活动

```text
vol -f memory.raw windows.registry.hivelist
vol -f memory.raw windows.registry.printkey --key "Software\\Microsoft\\Windows\\CurrentVersion\\Run"
vol -f memory.raw windows.registry.hivescan --dump
vol -f memory.raw windows.filescan
vol -f memory.raw windows.dumpfiles --pid <PID>
vol -f memory.raw windows.cmdline
vol -f memory.raw windows.consoles
vol -f memory.raw windows.svcscan
vol -f memory.raw windows.scheduled_tasks
vol -f memory.raw windows.timeliner
```

注册表、文件对象、服务、计划任务和命令历史要标注镜像时间与现场时间的差异。导出文件前确认授权和敏感内容处理方式，导出对象保留哈希和来源。

## Linux/macOS/虚拟机

Linux 可按实际插件使用 `linux.pslist`、`linux.pstree`、`linux.bash`、`linux.sockstat`、`linux.lsmod`、`linux.mount`、`linux.envars`；macOS 可使用 `mac.pslist`、`mac.pstree`、`mac.netstat`、`mac.lsmod`。VMware `.vmem`、VirtualBox/QEMU/Hyper-V 导出物先确认格式和完整性，再选择对应 profile/plugin，不凭扩展名套命令。

## 事件响应流程

```text
1. 保存原始镜像并计算哈希
2. 识别格式、系统、架构、采集范围和符号条件
3. 进程树/隐藏进程/命令行
4. 网络连接和可疑端点
5. DLL/模块/VAD/注入/YARA
6. 持久化、文件、服务、计划任务、用户活动
7. 对齐日志、告警、部署和其他现场
8. 导出必要对象并记录哈希
9. 交付事实、候选、反证和缺口
```

## 恶意软件分析边界

可以分析授权样本的进程、模块、网络、配置、字符串、持久化和注入证据；可以提出最小的后续隔离验证。不要在生产主机上运行未知样本、不要自动执行导出的载荷、不要外发凭据/Token/C2 明文，不把历史样本结论套到当前镜像。

## 证据判定

区分：

- 镜像直接观察到的进程、模块、连接、内存区和对象；
- 插件推导出的候选，如注入或隐藏进程；
- 结合日志/源码/时间线得到的因果解释；
- 因镜像不全、缺页、符号错配或采集时机无法确认的事项。

完整内存镜像通常不提供真实分配历史、网络包全量、GPU/设备状态或所有受保护内存。单次镜像和单个插件输出不能独立证明持续泄漏、攻击成功或根因。
