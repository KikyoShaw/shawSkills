---
name: sw-go-rust-reverse
description: >-
  当用户对自己拥有或明确授权的 stripped Go 或 Rust 原生二进制进行逆向分析、恢复运行时元数据、定位函数边界或分析语言运行时特征时使用。
  覆盖 Go pclntab/go.buildid/GoReSym/redress、Rust panic/crate 线索、字符串交叉引用、IDA/Ghidra/radare2、Frida 动态观察和 unsafe/async 状态机线索。
  不绑定具体样本或工具版本，默认不运行未知二进制、不外发样本或敏感配置。
---

# Go/Rust 原生二进制逆向

分析 stripped Go/Rust 发行二进制，恢复语言运行时元数据和可读函数映射，辅助静态/动态逆向。目标必须是用户拥有或明确授权的样本；原始文件只读，所有标注、dump 和修改写到副本。

## 适用范围

- stripped Go 二进制的 `go.buildid`、runtime、pclntab 和函数名恢复；
- Go interface、slice、string、goroutine/runtime、网络/加密路径识别；
- Rust panic 字符串、crate 路径、`rust_begin_unwind`、泛型实例化和 Tokio 状态机；
- IDA/Ghidra 配合 Go/Rust 插件、radare2、strings/rabin2；
- Frida 或调试器进行授权的运行时观察；
- Go/Rust 恶意样本或工具的防御研究，输出行为、配置和通信证据。

## 分析流程

1. 记录样本来源、授权、哈希、架构、操作系统、编译器和是否 stripped；
2. 用 strings/rabin2/file/元数据识别语言和运行时，保留原始证据；
3. Go：定位 `pclntab`、`go.buildid`、runtime 符号残留和函数表，使用 GoReSym/redress/IDA 插件恢复映射；
4. Rust：利用 panic 文本、crate 路径、符号线索和交叉引用定位函数、类型和 async 状态机；
5. 追踪字符串、配置、网络、加密、文件和进程行为，区分事实与推测；
6. 需要运行观察时只在隔离、授权环境执行，记录输入、日志、网络和退出状态；
7. 交付函数映射、证据、调用链、行为摘要、未恢复部分和后续最小取证。

## 工具与边界

- IDA/Ghidra/radare2 用于反编译和交叉引用；
- GoReSym/redress 用于 Go runtime metadata；
- strings/rabin2 用于快速分诊；
- Frida/调试器用于授权动态观察，注意 Go 调度栈和 Rust 优化/内联；
- 新编译器、LTO、strip 和泛型实例化可能改变布局，工具版本要和样本匹配；
- 不把恢复出的伪代码直接当作源码，不把一个字符串直接当作真实配置或 C2。

默认不安装逆向工具、不执行未知二进制、不注入进程、不外发样本、密钥、Token、C2 或用户数据。不提供针对真实目标的攻击、持久化、凭据窃取或规避检测操作。授权动态验证需要用户明确批准。

## 分工

`sw-go-rust-reverse` 负责 Go/Rust 原生二进制；`sw-dotnet-reverse-analysis` 负责托管 .NET/C#；`sw-c/cpp-development` 负责源代码；`sw-dump-analysis` 负责转储现场；`sw-security-review` 负责安全风险；`sw-debugging` 负责运行时根因。