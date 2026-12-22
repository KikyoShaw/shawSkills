---
name: sw-swiftui-development
description: >-
  当用户编写、审查或重构 SwiftUI 界面时使用。覆盖状态所有权、@State/@Binding/@Observable/@Environment、NavigationStack、Sheet、异步 UI 状态、
  View 组合、ForEach identity、列表、动画、可访问性、本地化、预览和版本兼容。适用于 iOS、macOS 或其他 SwiftUI 项目，默认不运行 Xcode 或修改文件。
---

# SwiftUI 开发

帮助设计和重构 SwiftUI 的数据流、视图结构和交互模式。先确认部署目标、SwiftUI/Observation 版本、设备平台、现有状态模式和用户需要设计、实现、审查还是性能分析。

## 适用请求

```text
/sw-swiftui-development 重构这个 SwiftUI 大视图，保持数据流稳定并拆成合理子视图。
/sw-swiftui-development 审查这个页面的 @State、@Binding、@Observable 和 Environment 使用。
/sw-swiftui-development 设计 NavigationStack、sheet 和 deep link 的状态模型。
/sw-swiftui-development 检查这个异步页面的 loading、error、取消和刷新状态。
```

## 状态与数据流

- 先决定状态所有者，再选择 wrapper：本地状态用 `@State`，父级值传递用 `@Binding`，共享服务用 Environment，注入模型优先显式传递；
- iOS 17+ 使用 Observation 时检查 `@Observable`、`@State` 和 `@Bindable` 的实际所有权；旧部署目标保留 `ObservableObject`/`@StateObject`/`@ObservedObject` 的正确边界；
- 不把传入值再次声明为 `@State`，不把每个共享依赖都放进 `@EnvironmentObject`；
- 检查 `ForEach` 稳定 identity、列表行数量、状态恢复和条件分支带来的 identity churn；
- 业务逻辑和网络工作放到服务/模型，body 保持为 UI 状态表达。

## 导航、异步和交互

- 用 enum/模型表达 NavigationStack 路由和 sheet，避免多个互斥 Boolean；
- 使用 `.task`/`.task(id:)` 承载异步加载，处理 loading、success、empty、error、取消和重新进入；
- `.sheet(item:)` 适合选中对象，检查 dismiss、状态清理和深链路；
- 交互控件使用 Button/语义组件，添加可访问标签、焦点和动态字号支持；
- 动画和 transition 要有明确语义，支持减少动效偏好和版本 fallback。

## 视图结构和重构

- 大 body、重复区域、带状态/异步/分支的区块优先提取成专用 View 类型；
- 子视图接收最小明确输入，不把整个父状态对象无边界传下去；
- 避免用 ViewModel 复制本地状态；只有存在明确跨视图逻辑和生命周期需要时才引入；
- 从 body/onAppear/onChange/.task 中抽出非平凡副作用，保留清晰的调用入口；
- 预览使用自包含 mock，不依赖真实网络、服务或持久数据。

## 版本与验证

先确认最低 OS 和可用 API，版本新功能使用 `#available` 并提供合理 fallback。根据项目授权可建议 build、preview、XCTest/Swift Testing、UI 测试和 Instruments；没有运行时不报告编译、预览、交互或性能已通过。

## 分工与边界

`sw-swiftui-development` 负责 SwiftUI 通用结构、状态和交互；`sw-swift-development` 负责 Swift/Concurrency；`sw-swiftui-performance` 负责性能审计；`sw-swiftui-liquid-glass` 负责 Liquid Glass 专项。默认不启动 Xcode/App、不修改代码。
