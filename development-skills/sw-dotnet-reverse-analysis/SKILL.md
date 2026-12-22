---
name: sw-dotnet-reverse-analysis
description: >-
  当用户对自己拥有或明确授权的 .NET/C# EXE、DLL、托管 PE、Mono/Unity 托管层或相关样本进行逆向分析时使用。
  保留托管程序识别、dnSpyEx/ILSpy/dnlib、混淆器识别、de4dot 脱混淆、C# 与 IL 分析、async 状态机、动态调试、字符串/配置解密、
  NativeAOT/IL2CPP 分流以及 IL patch 能力。也可用于授权的 loader、info-stealer、RAT 和 Sharp* 工具防御研究。
  默认以副本和证据留档为边界，不自动运行未知程序集、外发敏感数据或修改原始样本。
---

# .NET / C# 二进制逆向分析

完整分析 .NET/C# 编译产物，保留从识别、混淆检测、脱混淆、静态/动态分析到 IL 修改的完整工作流。目标必须是用户拥有或明确授权的样本；授权边界不改变技术能力，但决定是否可以运行、修改、导出或交付结果。

## 适用范围

- 托管 .NET PE、C# EXE/DLL、Mono/Unity 托管层；
- dnSpyEx/ILSpy 反编译、调试和 IL 编辑；
- ConfuserEx、SmartAssembly、Babel.NET、Eazfuscator、.NET Reactor 等混淆器识别和脱混淆；
- .NET loader、info-stealer、RAT、Rubeus、SharpHound、SharpShell 等授权样本的防御分析；
- 字符串、资源、配置、解密器、C2 和密钥逻辑分析；
- C# 或 IL patch、校验/判断修改、keygen/授权逻辑研究；
- NativeAOT、IL2CPP 和纯 native 目标的识别与分流。

纯 native PE、NativeAOT 或 IL2CPP 编译产物的深度部分应切换到 native reverse、IDA 或 radare2；本技能保留识别和切换提示。

## 核心原则

1. **先识别再分析**：确认 CLR Runtime Header、metadata 流、`mscoree`/`_CorExeMain` 或托管运行特征；不要把纯 native PE 当成托管程序集。
2. **IL 与 C# 互相校验**：C# 反编译视图用于浏览和定位，关键判断、加密逻辑、async/yield 状态机和 patch 必须用 IL 视图确认。
3. **先保留原样本**：原始 EXE/DLL 只读；脱混淆、解密和 patch 输出到新文件，记录 SHA-256、工具版本、参数和修改点。
4. **证据化输出**：配置、字符串、C2、key、关键方法、IL diff、清理样本和 patched 样本都应有可追溯记录；敏感值默认脱敏。
5. **动态操作要受控**：只运行授权样本，优先隔离环境；不把未知程序集加载进当前开发进程，不自动联网、不自动执行外部 payload。

## 工具链

| 能力 | 首选 | 作用 |
|---|---|---|
| 反编译、调试、IL 编辑 | dnSpyEx | 托管程序集分析和 patch |
| 轻量 CLI/无头反编译 | ILSpy / ilspycmd | 批量和脚本化浏览 |
| 脱混淆 | de4dot | ConfuserEx、SmartAssembly 等常见混淆器 |
| 混淆器识别 | Detect It Easy / file | 确认壳和保护类型 |
| 编程化 metadata/IL | dnlib | 批量修改、解密器和 metadata 操作 |
| AI 辅助 | dnSpy MCP（若已连接） | 通过工具做 decompile/IL inspection |

Windows 常用 dnSpyEx + de4dot；Linux/macOS 可用 ilspycmd + dotnet runtime。工具安装、版本、路径和 MCP 连接由环境提供，不由加载技能自动完成。详细工具矩阵见 `references/sharp-tools.md`。

## 六阶段工作流

### 1. Identify：识别托管身份

检查 CLR Runtime Header、metadata streams（`#~`、`#Strings`、`#US`、`#GUID`、`#Blob`）、`mscorlib`/`System.Private.CoreLib` 和入口特征。NativeAOT 没有常规 CLR 头，深度分析切 native 工具；IL2CPP 同样切 native 路径。

### 2. Detect：检测混淆器

使用 DIE、de4dot 检测和 dnSpyEx 观察乱码命名、控制流平坦化、字符串加密、资源压缩、anti-tamper 和反调试特征。参考 `references/obfuscators.md`。

### 3. Deobfuscate：脱混淆

保留原样本，使用 de4dot 自动识别或指定混淆器类型；对新版/私改保护，按授权样本选择 anti-tamper 分析、运行时 dump、dnlib 或手动处理。每一步输出都单独保存并记录来源，不能覆盖原文件。

### 4. Static Analyze：静态分析

先用 C# 视图快速定位，再切 IL 视图确认：

- `Main`、`Startup`、模块初始化器 `<module>.cctor`；
- `flag`、`password`、`verify`、`check`、`encrypt`、`http`、`Config` 等关键逻辑；
- 字符串反引用、资源、解密方法、状态机 `MoveNext()`；
- 方法签名、控制流、异常路径、调用者和敏感数据流。

### 5. Dynamic：动态调试

在授权隔离环境中使用 dnSpyEx 调试器启动或附加：

- 在关键方法入口和异常处断点；
- 观察运行时解密后的字符串、配置、C2、对象值和异常驱动控制流；
- 检查反调试、环境检查、模块初始化和状态机路径；
- 记录调试条件、样本版本和必要的脱敏结果。

### 6. Patch：按需修改

对授权样本可以保留完整 patch 能力：

- C# Edit Method 或 IL 编辑；
- 修改判断、常量、字符串、校验和授权逻辑；
- 删除/替换指定校验路径；
- 修改 async 状态机或 `MoveNext()`；
- 使用 dnlib 批量修改 metadata/IL；
- 保存为 `target-patched.exe`/`.dll`，保留原文件和 `il-diff.txt`。

关键 patch 优先以 IL 视图校验，避免 C# 重编译丢失状态机、闭包、引用或原始控制流。保存后需要独立验证签名、加载、行为和回滚条件；没有运行验证时不报告 patch 已成功。

## 证据与产物

建议使用独立分析目录，保留：

```text
target-original.exe       # 原始样本，只读
target-clean.exe          # 脱混淆副本
target-decrypted.exe      # 解密/重建副本（如有）
target-patched.exe        # patch 副本（如有）
notes.md                  # 混淆器、入口、关键方法和证据
config-redacted.json      # 脱敏配置/C2/key 摘要
il-diff.txt               # patch 前后 IL 对照
hashes.txt                # 样本和产物哈希
```

不要将真实凭据、Token、Cookie、私钥、完整 C2 配置或用户数据写入普通报告；交付时脱敏并说明证据缺口。

## 与其他技能分工

- `sw-dotnet-reverse-analysis`：已编译 .NET/C# 二进制的反编译、脱混淆、调试、IL 和 patch；
- `sw-csharp-development`：C#/.NET 源码开发、审查、测试和性能；
- `sw-cpp-development`/`sw-c-development`：C/C++ 和 native 组件；
- `sw-dump-analysis`：dump、崩溃、卡死和内存现场；
- `sw-debugging`：已有日志/现象后的根因定位；
- `sw-security-review`：代码与系统安全风险和攻击路径。

## 执行边界

保留原版逆向、脱混淆、动态调试、IL patch、keygen/授权逻辑、Sharp*、loader、info-stealer、RAT 和 C2 分析能力，但默认要求样本归属或明确授权。不会自动运行未知程序集、修改原始文件、外发敏感信息、安装工具或联网下载。用户明确授权后，按目标、环境和风险范围执行最小必要操作。

## 参考文档

- [混淆器与脱混淆](references/obfuscators.md)
- [完整工作流与 IL patch](references/common-workflow.md)
- [工具、安装矩阵与 dnSpy MCP](references/sharp-tools.md)

上述参考文档保留原版技术细节，入口规则负责范围、样本保护和证据边界。
