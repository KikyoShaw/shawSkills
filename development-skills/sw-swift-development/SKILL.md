---
name: sw-swift-development
description: >-
  当用户开发、审查、调试或优化 Swift 代码时使用。覆盖 Optional、集合、struct/class、protocol、错误处理、Swift Concurrency、actor、Sendable、
  @MainActor、async/await、取消、测试和性能。先确认 Swift/toolchain、部署目标和并发检查设置，不绑定 iOS、macOS 或具体项目，
  默认不自动编译、运行、安装工具或修改文件。
---

# Swift 开发

为 Swift 项目提供语言、资源、并发、测试和性能指导。先确认 Swift 版本、Xcode/toolchain、iOS/macOS/其他 target、部署版本、项目并发设置、线程模型和用户需要的工作类型。

## 适用请求

```text
/sw-swift-development 审查这段 Swift 的 Optional、值/引用语义和错误处理。
/sw-swift-development 修复 Swift 6 的 actor isolation 和 Sendable 编译诊断，先说明最小改法。
/sw-swift-development 分析这个 async/await 流程的取消、任务生命周期和竞态，只读不编译。
/sw-swift-development 为这个 Swift 模块设计 XCTest 和并发验证方案。
```

## 语言实践

- 用 `guard`、optional binding、`map/flatMap` 和 `??` 处理可空值；不使用无依据的强制解包或 `try!`；
- 默认使用 struct/value semantics，只有需要身份、继承或共享引用时才用 class；
- 用 protocol、composition、enum/associated value 和明确错误类型表达契约；
- 使用集合转换、key path 和泛型时检查可读性、复制/写时复制和实际分配；
- 检查错误传播、资源清理、文件/网络/Task 生命周期和取消路径；
- 版本敏感的语法、API 和编译器行为以项目实际 Swift/Xcode/部署目标为准。

## Swift Concurrency

- 确认 `@MainActor`、actor、`nonisolated`、global actor 和默认隔离模式；
- 对 UI 状态使用正确的主 actor 隔离；后台 CPU/I/O 工作移出主 actor，但不把 `Task.detached` 当成通用修复；
- 只在真正满足线程安全不变量时添加 `Sendable`，谨慎使用 `@unchecked Sendable`；
- 检查 Task、TaskGroup、async let、取消传播、优先级、父子关系和退出清理；
- 捕获 `CancellationError` 时不把正常取消误报为失败；
- 共享可变状态优先放进 actor 或使用不可变/value 类型，检查跨 actor 数据传递和竞态。

## 测试、调试和性能

根据项目实际工具选择 XCTest、Swift Testing、Concurrency testing、Instruments、Time Profiler、Allocations、Leaks、Thread Sanitizer 或其他工具。验证计划写清 Swift/Xcode/设备、输入、预期信号、失败路径和未覆盖条件。没有实际运行时，不报告编译通过、无数据竞争、无泄漏或性能提升。

## 分工与边界

`sw-swift-development` 负责 Swift 语言和并发；`sw-swiftui-development` 负责 SwiftUI 结构和状态；`sw-swiftui-performance` 负责 SwiftUI 性能证据；`sw-code-review` 负责跨语言变更审查；`sw-debugging` 负责运行时根因。默认不编译、不启动 App、不安装 Xcode 工具、不修改文件。
