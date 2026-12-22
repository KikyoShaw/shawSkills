---
name: sw-swiftui-liquid-glass
description: >-
  当用户明确要求实现或审查 SwiftUI Liquid Glass API 时使用。覆盖 glassEffect、GlassEffectContainer、玻璃按钮、interactive、glassEffectID、
  modifier 顺序、形状/间距一致性、iOS 26 availability 和旧系统 fallback。只在确实使用 Liquid Glass 时触发，不替代通用 SwiftUI 设计或性能审计。
---

# SwiftUI Liquid Glass

实现或审查 SwiftUI Liquid Glass，优先使用系统 API，并为不支持的部署目标提供 fallback。先确认平台、最低 OS、SwiftUI/Xcode 版本、目标组件和用户是否明确要求玻璃效果。

## 核心规则

- 优先原生 `glassEffect`、`GlassEffectContainer`、`.buttonStyle(.glass)`/`.glassProminent`，不默认用自定义 blur 替代；
- 多个相关玻璃元素使用 `GlassEffectContainer` 并保持合理 spacing；
- `.glassEffect(...)` 放在布局和外观 modifier 之后；
- 只有可点击/可聚焦的元素使用 `.interactive()`；
- 相关元素保持形状、tint、层级和间距一致；
- 需要 morphing 时使用 `glassEffectID` + `@Namespace`，只在视图层级确实带动画变化时启用；
- iOS 26+ API 必须使用 `#available`，为旧系统提供清晰的 material/普通背景 fallback。

## 审查清单

- 是否有最低系统版本检查和 fallback；
- 是否正确包裹多个玻璃元素；
- modifier 顺序是否稳定；
- interactive 是否只用于有真实交互的元素；
- 形状和 tint 是否统一；
- 动画和 morphing 是否对应真实状态变化；
- 是否考虑可访问性、减少动效、性能和触控目标。

默认只读审查和方案设计；不运行 Xcode、编译 App、安装 SDK 或修改代码。没有实际设备/运行验证时不报告玻璃效果和性能已确认。
