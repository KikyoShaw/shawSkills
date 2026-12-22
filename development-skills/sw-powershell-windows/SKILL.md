---
name: sw-powershell-windows
description: >-
  当用户需要编写、解释、审查或排查 Windows PowerShell 5.1/7 的命令、脚本、模块或自动化流程时使用。
  关注对象管道、参数绑定、引号与转义、路径和编码、cmdlet 与原生命令的错误流、退出码、进程/服务/注册表/计划任务操作、幂等和失败恢复。
  需要项目业务架构、Git 协作、dump 取证、性能采集或服务器角色管理时，转交对应专项技能；默认不安装模块、不提权、不修改系统或运行命令。
---

# Windows PowerShell 编程与自动化

帮助在 Windows PowerShell 5.1 和 PowerShell 7 中编写可诊断、可重复执行的命令与脚本。先确认版本、运行账户、权限、外部程序和副作用，再选择语法、错误处理和 Windows API/命令调用方式。

本技能关注 PowerShell 语言与 Windows 自动化边界，不绑定某个项目、仓库或业务。它可以解释和生成脚本，也可以在用户明确授权且工具可用时协助执行；加载技能本身不代表已经执行、安装或修改任何东西。

## 适用请求

```text
/sw-powershell-windows 检查这段 PowerShell 5.1 脚本的语法、错误处理和退出码。
/sw-powershell-windows 写一个兼容 PowerShell 5.1 的脚本，启动程序、等待退出并保存标准输出和错误输出。
/sw-powershell-windows 为什么 `$?` 是 True，但外部 exe 实际失败了？
/sw-powershell-windows 这个脚本在中文路径和 PowerShell 7 下编码不一致，帮我找出原因。
/sw-powershell-windows 创建 Windows 服务或计划任务时，设计幂等、权限检查和失败恢复。
```

支持四类工作：

1. 解释 PowerShell 和 Windows 命令语义；
2. 编写、重构和审查 `.ps1`、函数或模块；
3. 排查语法、运行时、权限、错误流、退出码和资源清理问题；
4. 设计可重复执行、可诊断、有明确失败边界的 Windows 自动化。

## 先确认上下文

开始前从请求和已有材料提取：

| 输入 | 需要明确的内容 |
|---|---|
| 版本 | Windows PowerShell 5.1、PowerShell 7，还是未知 |
| 目标 | 文件、目录、进程、服务、注册表、计划任务、事件日志或外部 CLI |
| 当前行为 | 报错文本、错误行、标准输出、标准错误、退出码和实际结果 |
| 运行环境 | Windows 版本、位数、运行账户、管理员权限、CI、服务或远程会话 |
| 交付形式 | 解释、命令片段、完整脚本、补丁、排错步骤或设计建议 |
| 副作用 | 是否允许启动进程、写文件、修改系统、联网、提权或远程执行 |

版本或权限会改变方案时，先标明假设。不能把 PowerShell 7 语法直接当成 Windows PowerShell 5.1 兼容写法，也不能把当前机器有某个模块当成目标机器必然具备。

只有源码和报错时，可以先做静态分析；没有执行授权、工具或目标环境时，不能声称脚本已运行或业务已验证。

## 处理流程

1. **固定版本和范围。** 区分 PowerShell 语言问题、Windows 权限/环境问题和外部程序自身问题。
2. **理解数据流。** 追踪对象类型、管道输入、参数绑定、输出、错误流和资源生命周期，不只看出错行。
3. **选择兼容模式。** 对 PowerShell 5.1/7 的语法、编码、重定向和原生命令行为单独说明。
4. **设计失败路径。** 明确终止条件、清理、重试上限、幂等条件、回滚和退出结果。
5. **交付可检查结果。** 给出代码或命令、关键机制、成功判据、失败诊断和未执行项。

## PowerShell 语法与运行模型

### 表达式、参数模式和逻辑运算

PowerShell 同时有表达式模式和命令参数模式。命令参数中的 `-Name`、数组、字符串和脚本块不一定按普通表达式解析，因此逻辑运算符附近要明确边界。

当把 cmdlet 的结果与另一个条件组合时，把每个调用写成独立表达式：

```powershell
if ((Test-Path -LiteralPath $first) -or (Test-Path -LiteralPath $second)) {
    # ...
}
```

这不是“所有 cmdlet 都必须加括号”的通用规则。单独的管道、参数值和已经存入变量的布尔表达式不需要为了形式添加括号。

- `-and`、`-or`、`-not` 是 PowerShell 的逻辑运算符；用括号表达优先级。
- PowerShell 7 支持 `&&`、`||` 等链式运算；Windows PowerShell 5.1 不能直接使用这些语法。
- `&` 是调用运算符，用于执行变量或带空格路径中的程序，例如 `& $exePath @arguments`。
- `;` 只表示顺序执行，不代表前一条命令成功；需要成功门禁时显式检查状态。
- 管道传递对象，通常不等同于 Bash/CMD 的文本管道；只有调用原生命令或显式转换时才按文本处理。

### 引号、变量和子表达式

- 单引号字符串不展开变量；双引号字符串会展开变量和子表达式。
- `"Value: $($object.Property.SubProperty)"` 是合法语法，不需要因为属性链复杂就必然拆成临时变量；对象可能为空、需要复用或要改善诊断时再拆分。
- 路径、正则、JSON 和外部命令参数中的引号要按目标 API 的解析规则处理，不能只按 PowerShell 字符串表面判断。
- 需要保留多行文本时使用 here-string，并确认目标文件编码和结尾换行。
- 反引号是 PowerShell 转义符，但容易在多行命令中造成不可见错误；优先使用参数数组、括号、splatting 或自然的多行语法。

### Null、集合和类型

- 访问属性前判断值是否可能为 `$null`；需要区分 null、空字符串、空数组、空白字符串和数值 0。
- `$value -and ...` 可以作为短路检查，但不要把任意对象的布尔转换当成业务有效性判断。
- 初始化集合时可以使用 `$items = @()`；大量循环追加不应默认使用 `$items += $item`，它会反复复制数组。大集合优先使用 `System.Collections.Generic.List[T]` 或一次性管道收集。
- `@($value)` 可以把单值和多值统一成数组，但要确认这不会改变调用方所需的标量语义。
- 参数使用 `[CmdletBinding()]`、`param(...)`、明确类型和 `Validate*` 属性时，错误更容易在入口暴露；类型转换失败要保留原始输入和参数名。

## 路径、编码和 JSON

### 路径

- 组合路径优先使用 `Join-Path` 或 .NET `System.IO.Path`；不要手工拼接 `\`，尤其是相对路径、UNC 路径和可能带尾分隔符的路径。
- 使用 `-LiteralPath` 处理用户给出的文件名，避免 `[`、`]`、`*`、`?` 被当成通配符。
- 可执行文件路径含空格时使用调用运算符：`& "C:\Program Files\Tool\tool.exe" @arguments`。
- 脚本和模块中优先使用 `$PSScriptRoot`；`$MyInvocation.MyCommand.Path` 适用于部分场景，但在交互调用、函数和宿主中可能为空或语义不同。
- UNC、长路径、权限、重解析点和不同 provider 的路径行为需要单独说明；`Join-Path` 只负责拼接，不自动解决这些平台限制。

### 编码和重定向

不要把“只允许 ASCII”当成 PowerShell 的普遍规则。PowerShell 支持 Unicode；真正需要确认的是：

- Windows PowerShell 5.1 和 PowerShell 7 的默认源码、控制台、文件和原生命令输出编码可能不同；
- 脚本文件是否带 BOM、目标程序期望的编码、日志是否会被其他工具读取；
- `>`、`Out-File`、`Set-Content`、`[IO.File]` 和原生命令重定向的字节/文本行为；
- 需要保留二进制时不要把管道当文本转换；需要写文本时显式选择适合目标版本的 `-Encoding`。

可按以下方向选择：Windows PowerShell 5.1 的 `-Encoding UTF8` 通常写入带 BOM 的 UTF-8；PowerShell 7 的 `utf8` 通常是不带 BOM 的 UTF-8；`utf8NoBOM` 不能当作 Windows PowerShell 5.1 的通用参数。若目标必须统一字节格式，应按实际版本使用兼容的 .NET `System.Text.UTF8Encoding` 或专门的文件写入方式，并在目标工具上回读验证。

原生命令的输入/输出还可能受 `$OutputEncoding` 和 `[Console]::OutputEncoding` 影响；文件重定向、控制台输出和进程 stdin 不要混为同一种编码设置。先确定下游工具和 PowerShell 版本，再决定 UTF-8、UTF-8 BOM、UTF-16 或其他编码。编码不明确时交付假设和验证命令，不把乱码直接归因于脚本逻辑。

### JSON

- `ConvertFrom-Json` 读取嵌套对象前确认输入是完整文本；需要整文件时通常使用 `Get-Content -Raw`。
- `ConvertTo-Json` 的默认深度有限；嵌套对象应按真实结构设置 `-Depth`，不要机械固定为 10。
- 记录序列化后的编码、敏感字段、数组/标量变化和循环引用限制。
- 写配置前明确是否覆盖原文件，优先写临时文件、验证内容后再替换，并保留失败恢复路径。

## 错误流、异常和退出码

### Cmdlet 错误

跨版本模板固定使用 `Set-StrictMode -Version 2`；`Latest` 会随引擎版本变化，不适合作为需要同时支持 5.1/7 的稳定契约。目标版本已固定时，可以单独评估更严格版本的兼容性。

PowerShell 的错误至少要区分终止错误、非终止错误、`ErrorRecord`、警告/信息输出和函数返回值。非终止错误不会自动进入 `catch`，需要在关键调用上使用 `-ErrorAction Stop` 或显式检查结果。

```powershell
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $InputPath
)

Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'

try {
    $item = Get-Item -LiteralPath $InputPath -ErrorAction Stop
    # 继续处理 $item
}
catch {
    $record = $_
    $message = "读取 '$InputPath' 失败: $($record.Exception.Message)"
    Write-Error $message
    throw
}
finally {
    # 释放本流程创建的资源；不要清理仍由调用方拥有的资源
}
```

- `try/catch/finally` 中可以使用 `return`；`finally` 仍应承担必要清理。是否在 `try` 中返回取决于函数契约和资源所有权，不是绝对禁令。
- 空 `catch`、无条件 `SilentlyContinue` 和只输出“失败”但不保留原始异常都会降低可诊断性。
- 可恢复错误需要明确重试对象、次数、退避、幂等条件和终止原因；不可恢复错误应尽早停止并保留上下文。
- 可复用函数优先 `throw` 或返回明确结果对象；只有脚本最外层入口在明确需要进程退出码时才使用 `exit`。不要让模块或 dot-source 脚本意外终止宿主进程。

### 原生命令错误

`$?`、`$LASTEXITCODE`、`$Error` 和原生命令的标准输出/标准错误表达不同事实：

- `$?` 表示最近 PowerShell 操作的成功状态，不能单独证明外部程序业务成功；
- `$LASTEXITCODE` 保存最近原生命令的退出码，但要确认它对应哪一条命令，并避免被后续命令覆盖；
- 原生命令可能只向标准错误写提示而返回 0，也可能返回非 0 但没有可读错误文本；
- PowerShell 版本和相关配置会影响原生命令错误是否进入 PowerShell 错误流；PowerShell 7 的 `$PSNativeCommandUseErrorActionPreference`（若启用/可用）会改变偏好变量对原生命令错误的作用，不能只依赖 `$ErrorActionPreference`。
- `2>&1` 或 `*>&1` 会合并流，可能改变输出对象和后续判断方式；合并后的文本/错误记录仍不能替代退出码和实际产物检查。

调用外部程序时保存路径、参数、stdout、stderr、退出码和实际产物，再判断成功：

```powershell
$stdoutPath = Join-Path $workDir 'stdout.log'
$stderrPath = Join-Path $workDir 'stderr.log'

$process = Start-Process -FilePath $exePath `
    -ArgumentList $arguments `
    -RedirectStandardOutput $stdoutPath `
    -RedirectStandardError $stderrPath `
    -PassThru

$process.WaitForExit()
$exitCode = $process.ExitCode

if ($exitCode -ne 0) {
    try {
        $stderr = Get-Content -LiteralPath $stderrPath -Raw -ErrorAction Stop
    }
    catch {
        $stderr = "<无法读取 stderr 日志: $($_.Exception.Message)>"
    }
    throw "外部程序失败，退出码=$exitCode，错误=$stderr"
}
```

`Start-Process -ArgumentList` 的参数转义仍受目标程序解析规则影响；复杂或不受信任输入不能通过字符串拼接直接注入命令行。没有执行权限或实际工具时，只给出模式，不声称退出码已验证。

## Windows 自动化模式

### 进程

启动、等待、终止或重启进程前固定目标路径、参数、工作目录、环境变量、运行账户和超时。区分“进程启动成功”“进程正常退出”“业务任务成功”和“输出文件生成成功”。超时后先记录进程状态和已生成的证据，再决定是否停止，不无条件重复启动。

### 服务

创建、启动、停止、重启或修改服务时确认服务名、显示名、依赖、启动账户、恢复动作和目标主机。脚本应先读取当前状态，再执行需要的变更；重复执行不应重复创建或覆盖未知配置；失败时记录已经写入的字段和恢复办法。

### 注册表、计划任务和事件日志

这些操作可能改变系统持久状态：

- 先确认 hive、键路径、值类型、任务/服务身份和权限；
- 读取和写入使用明确的 `-LiteralPath` 或 provider 语义；
- 修改前保留原值或导出范围，写入后读取回验；
- 删除、清理日志、禁用任务和改 ACL 必须明确对象、范围、恢复方式和副作用；
- 计划任务命令行要考虑账户、工作目录、环境变量、引号、凭据和最高权限设置。

服务器角色、IIS、Active Directory、Windows Update 和生产基础设施配置应优先转给 `windows-server` 或对应运维技能；本技能只补 PowerShell 语义和脚本层问题。

## 幂等、清理和安全边界

设计会重复运行的脚本时：

1. 先探测当前状态，不把“创建”当成唯一路径；
2. 对可能并发启动的实例增加锁、租约、原子替换或 compare-before-write；不能把顺序重复执行的幂等性当成并发安全；
3. 对已满足状态返回明确结果，对部分状态执行最小修复；
4. 对覆盖、删除和迁移保留备份、临时文件或回滚信息；
5. 使用有限重试和超时，不用无限循环掩盖依赖故障；
6. finally 只清理本次创建且仍归本流程拥有的资源；
7. 输出中区分已完成、跳过、失败、未确认和未执行。

编写会修改系统状态的可复用函数时，优先使用 `[CmdletBinding(SupportsShouldProcess)]`，将写入包在 `$PSCmdlet.ShouldProcess(...)` 中，并让 `-WhatIf`/`-Confirm` 能预览和确认副作用。脚本入口仍需自行固定目标、权限和回滚范围。

安全边界：

- 不通过脚本悄悄绕过执行策略、UAC、权限或安全产品；
- 不把凭据、Token、Cookie、私钥或完整敏感配置写入日志；
- 不将未经验证的用户输入拼进命令行、注册表路径或脚本代码；
- 不自动下载、安装或导入模块；需要依赖时说明来源、版本和安装前提；
- 不自动删除文件、改系统配置、注册服务、远程执行或启动未知程序；
- 用户明确授权有副作用的操作时，仍要先固定目标和范围，并在结果中记录实际状态。

## 失败处理

| 情况 | 处理 |
|---|---|
| PowerShell 版本未知 | 标明版本差异；需要兼容时优先给 5.1 可用写法，并指出 7 的增强语法 |
| 报错不完整 | 请求最小代码、错误行、完整错误记录、实际命令和运行上下文；不能凭空归因 |
| cmdlet 返回非终止错误 | 在关键调用使用 `-ErrorAction Stop` 或显式判断；不要只依赖全局偏好 |
| 外部程序失败 | 同时保存 stdout、stderr、`$LASTEXITCODE` 和实际产物状态 |
| 权限/UAC 拒绝 | 说明需要的权限和作用域，不自动提权 |
| 执行策略阻止 | 解释策略和作用域，给出合规检查路径，不直接绕过 |
| 编码不一致 | 记录 PowerShell 版本、文件编码、控制台和下游工具，给出针对性转换方式 |
| 文件/注册表/服务部分成功 | 列出已完成和未完成字段，保留恢复路径，不伪装成全成功 |
| 进程等待或脚本卡住 | 检查等待、交互提示、超时、进程生命周期和锁；不无条件重启 |
| 模块或外部工具缺失 | 明确版本和安装条件，不自动安装 |
| 未获运行授权 | 只做静态分析和命令设计，不声称已执行 |

## 输出与完成标准

每次输出尽量包含：

1. PowerShell 版本、Windows 版本和权限假设；
2. 推荐的命令、函数或脚本；
3. 关键语法、对象类型、错误流或 Windows 机制解释；
4. 成功判据，包括退出码、输出、状态回读或实际产物；
5. 失败路径、清理、重试和恢复条件；
6. 副作用和安全边界；
7. 需要用户执行的验证步骤，以及本轮未执行的部分。

只有在脚本语法、版本兼容、关键错误路径、副作用范围和验证边界都已说明时，才能称为完成。脚本能够解析或静态逻辑看起来正确，不等于外部程序、权限、系统状态和业务流程已经验证。

## 与其他技能分工

- `sw-git-workflow`：分支、提交、冲突、推送和发布；本技能只处理 PowerShell 如何调用 Git。
- `sw-debugging`：通用问题调查和根因验证；本技能补 PowerShell 的对象、错误流和退出码语义。
- `sw-dump-analysis`：dump、崩溃、卡死和内存现场；本技能只处理其中的 PowerShell 命令承载问题。
- `sw-performance-monitor`：CPU、内存、GPU、显存和 I/O 采集；本技能不凭脚本趋势判断性能根因。
- `sw-csharp-development`：C#/.NET 源码开发和审查；本技能不替代 C# 语言或 .NET 架构分析。
- `sw-file-organizer`：文件整理业务与冲突/回滚计划；本技能只处理其中的 PowerShell 实现语义。
- `sw-mcp-builder`：MCP 工具和协议设计；本技能可处理 PowerShell 作为 MCP 后端时的调用和错误边界。
- `windows-server`：IIS、AD、Windows Update 和服务器运维；本技能只补通用 PowerShell 语义。

## 不应触发的相邻请求

| 请求 | 处理 |
|---|---|
| 在 Ubuntu 上写 Bash 脚本 | 使用对应 Shell/平台技能 |
| 修改 C#、WPF 或 ASP.NET 业务代码 | 使用 C# 或项目专项技能；只有脚本层问题才进入本技能 |
| 分析 Huya 日志并判断黑屏根因 | 使用 `huya-log-analysis` 或项目诊断技能 |
| 分析 dump、堆或崩溃转储 | 使用 `sw-dump-analysis` |
| 监控客户端 CPU、GPU 或内存 | 使用 `sw-performance-monitor` |
| 只执行一条已知命令 | 不必加载本技能；只有出现 PowerShell 语义、错误流、编码或权限问题时再触发 |

## 教学示例

以下示例只说明处理方式，不代表已在目标机器执行。

用户请求：

> 这段 PowerShell 5.1 调用 `tool.exe`，命令没有抛异常，但任务实际失败了，帮我检查。

处理要点：

- 读取完整调用和目标程序参数解析方式；
- 区分 `$?`、`$LASTEXITCODE`、stderr 和生成文件状态；
- 检查后续命令是否覆盖了 `$LASTEXITCODE`；
- 给出保存 stdout/stderr、等待进程、读取退出码和失败时抛出异常的写法；
- 明确没有实际运行时，只能交付源码判断和待执行验证步骤。

## 限制

本技能不包含 PowerShell 引擎、Windows API、外部模块或实际执行器。工具、权限、目标机器和依赖由环境提供。没有相应能力时继续可由源码和错误材料支持的分析，并准确标明未知；不把文档建议、静态检查或命令草稿写成运行成功。
