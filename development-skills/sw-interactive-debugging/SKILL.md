---
name: sw-interactive-debugging
description: >-
  当用户需要通过 DAP 对运行中的程序进行交互式调试时使用，包括启动或附加进程、设置断点/条件断点/异常断点、单步执行、查看变量和调用栈、
  求值表达式以及管理并行调试会话。支持 Python、Go、Node/TypeScript、Rust、C/C++ 等具有 DAP 后端的语言。
  运行、暂停、求值、重启或终止目标进程都需要明确授权；没有 dap 或后端时只说明准备方式，不自动安装或启动程序。
---

# 交互式调试

通过 DAP 直接观察正在运行的程序状态。它补充 `sw-debugging` 的源码、日志和根因分析：当静态阅读无法确认实际值、执行路径或调用顺序时，使用断点、单步、变量、调用栈和表达式求值获取运行证据。

## 适用请求

```text
/sw-interactive-debugging 在这个函数设置条件断点，观察变量何时变错。
/sw-interactive-debugging 附加到已经运行的进程，查看当前调用栈和局部变量，先说明权限和副作用。
/sw-interactive-debugging 调试这个 Python/Go/Node 程序的异常路径，不要自动终止目标进程。
/sw-interactive-debugging 为这个多线程程序设计 DAP 调试步骤，先不启动程序。
```

## 前置条件和授权

- 需要 `dap` CLI，以及目标语言对应的 DAP 后端；
- 需要用户明确说明启动文件、附加地址/端口或 PID、backend、工作目录和参数；
- 安装 `dap`、调试器后端或其他依赖必须单独获得授权；
- 附加、暂停、单步、表达式求值、修改运行时变量、重启和终止目标都可能改变真实程序状态；
- 默认不启动、暂停、重启或终止程序，不写入目标文件，不读取超出调试所需的敏感数据；
- 目标进程、源代码和调试符号必须属于用户或明确授权的范围。

运行前先检查目标架构、源码映射、调试符号、编译优化、监听地址和端口，以及程序是否允许调试器附加。缺少关键输入时先询问，不根据文件扩展名猜测后端。

## 会话策略

根据已知程度选择最小观察方式：

1. **有明确假设**：在假设相关的文件/行设置断点；
2. **循环或高频路径**：使用条件断点，避免无条件暂停造成噪声；
3. **入口未知**：小程序可 `--stop-on-entry`，大型程序优先在边界和状态转换处设置断点；
4. **异常位置未知**：使用后端支持的 exception breakpoint；
5. **进程已运行**：使用 `--pid` 或 `--attach`，不重启目标；
6. **并行会话**：使用唯一 `--session`，避免不同调试任务共享状态。

## 常用操作

命令参数以实际 `dap --help` 和 backend 支持为准，典型流程是：

```text
dap debug <file> --break <file:line>
dap debug <file> --break "<file:line:condition>"
dap debug <file> --stop-on-entry
dap debug <file> --break-on-exception <raised|all>
dap debug --attach <host:port> --backend <name>
dap debug --pid <PID> --backend <name>

dap continue
dap step
dap step in
dap eval "<expression>" --frame <level>
dap break add <file:line>
dap break list
dap break clear
dap stop
```

不要假设所有 backend 都支持相同的命令、异常类型、PID attach、表达式求值或线程控制；以实际帮助和返回结果为准。

## 调试思路

每次观察前写出可证伪假设，例如：“我认为状态在调用者传入时已经错误，因为被调函数入口的值与预期不同。”在断点处检查：

- 当前行和实际执行路径；
- 局部变量、参数和对象状态；
- 当前线程/任务和调用栈；
- 输出、异常和退出码；
- 当前值首次偏离预期的栈帧。

如果同一位置连续两次假设被推翻，重新阅读代码并建立不同的理论。连续单步超过少量步骤时，退回到更有信息量的断点或条件断点。

## 断点和调用栈

优先在问题开始的位置设置断点，而不是只在错误表现处暂停：

- 数据格式或模块边界；
- 状态写入和转换；
- 导致错误分支的条件；
- 外部调用返回和错误处理；
- 资源创建、替换和释放。

变量在当前帧错误时，沿调用栈向上查看调用者传入值，直到找到首次变错的位置。不要在库内部无依据地设置大量断点，优先在项目调用点观察。

## 失败、退出和清理

连接失败、后端缺失、断点未绑定、源路径不匹配、程序提前退出、权限不足、表达式异常和会话断开都要如实记录。调试器输出的“已暂停”不等于根因已确认。

停止时：

- 默认只停止调试会话，不终止用户的目标程序；
- 只有用户明确要求且知道影响时才使用可能结束目标进程的 stop/terminate/restart 操作；
- 记录目标是否仍在运行、会话是否清理、断点是否需要移除；
- 不对陌生进程执行批量附加、暂停或终止。

## 与其他技能分工

- `sw-interactive-debugging`：DAP 连接、断点、单步、变量、调用栈和表达式；
- `sw-debugging`：日志、源码、现象和运行证据的因果分析；
- `sw-code-review`：变更级静态代码审查；
- `sw-dump-analysis`：dump、崩溃、卡死和内存现场；
- `sw-test-generation`：回归测试设计和测试代码。

## 交付

报告至少包含：目标/会话、backend、断点和操作、关键运行值、调用栈证据、已确认事实、被推翻的假设、未决问题、目标进程和资源状态、未执行的验证。脱敏输出变量、参数、路径和凭据，不把调试器命令成功写成修复成功。

## 参考资料

- [高级调试技巧](references/advanced-techniques.md)
- [调试器安装与后端](references/installing-debuggers.md)
- [install-dap.sh](scripts/install-dap.sh)：只有用户明确授权安装时才使用，不因加载 Skill 自动执行。
