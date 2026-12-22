---
name: sw-swiftui-performance
description: >-
  当用户报告 SwiftUI 渲染慢、滚动卡顿、掉帧、CPU/内存异常、视图更新过多或布局抖动时使用。
  先做代码级审查，再根据需要请求 Instruments trace/Time Profiler/SwiftUI timeline 证据，分析 invalidation、identity、布局、图片、动画和主线程工作。
  默认不自动采集、运行 Instruments、修改代码或宣称性能已改善。
---

# SwiftUI 性能审计

以代码和运行证据审计 SwiftUI 性能。先确认目标视图、复现步骤、设备/模拟器、Debug/Release、部署版本和症状类型，再区分代码怀疑与 trace 证据。

## 适用问题

- CPU 高、耗电或主线程阻塞；
- 滚动掉帧、动画卡顿或布局抖动；
- 内存增长、图片压力或大列表；
- 视图更新过多、状态传播过宽或 identity churn；
- 需要分析 `.trace`、Time Profiler 或 SwiftUI timeline。

## 代码优先审查

检查：

- 观察范围过宽、Environment 依赖过多造成的 invalidation storm；
- `ForEach` 不稳定 identity、列表结构变化和不必要重建；
- body/ViewBuilder 中昂贵计算、排序、过滤、格式化或对象创建；
- GeometryReader、PreferenceKey、复杂布局造成的 layout thrash；
- 主线程上的图片解码、缩放、同步 I/O 或 CPU 工作；
- 过宽的动画/transition、无意义的 `AnyView` 和大范围状态更新；
- 缓存、memoization、`equatable()` 和预计算是否真的比成本更低。

## 运行证据

如果代码无法闭合解释问题，请请求最小证据：

- Instruments `.trace` 或 SwiftUI timeline；
- Time Profiler 调用树、主线程覆盖和 Animation Hitches；
- 设备/OS/构建配置；
- 精确操作窗口和前后基线指标。

将热点、更新来源、时间窗和代码位置对齐。CPU 相关性、内存快照和一次卡顿不自动等同于根因或持续泄漏。

## 修复与验证

优先收窄状态、稳定 identity、移出 body 的重活、下采样图片、降低布局复杂度和减少无意义动画。修复后按相同设备、构建、操作和时间窗重录，比较 CPU、掉帧、内存峰值或更新次数。未重测时只报告建议和代码推演。

默认不运行 Instruments、不启动 App、不修改代码、不安装工具。用户明确授权后才执行最小采集。
